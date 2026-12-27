import imaplib
import email
from email import policy
from email.parser import BytesParser
import ssl
from datetime import date, timedelta
import logging
import config

logger = logging.getLogger(__name__)

# IMAP needs English month names, whatever the system language is.
_IMAP_MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def _imap_date(day: date) -> str:
    """Format a date for an IMAP search, e.g. 05-Dec-2026."""
    return f'{day.day:02d}-{_IMAP_MONTHS[day.month - 1]}-{day.year}'


def _search_uids(mail: imaplib.IMAP4, criteria: str) -> list[str]:
    """Return the UIDs matching an IMAP search in the selected folder."""
    status, data = mail.uid('SEARCH', None, criteria)
    if status != 'OK':
        raise imaplib.IMAP4.error(f"search {criteria} failed: {data}")
    return data[0].decode().split() if data and data[0] else []


def _mark_seen(mail: imaplib.IMAP4, uids: list[str]) -> None:
    """Mark emails in the selected folder as read, in batches."""
    for i in range(0, len(uids), 200):
        status, data = mail.uid('STORE', ','.join(uids[i:i + 200]), '+FLAGS', '(\\Seen)')
        if status != 'OK':
            raise imaplib.IMAP4.error(f"marking as read failed: {data}")


def _skip_old_emails(mail: imaplib.IMAP4, folder_name: str, cutoff: date) -> None:
    """Mark unread emails received before `cutoff` as read, without processing them."""
    try:
        old_uids = _search_uids(mail, f'(UNSEEN BEFORE {_imap_date(cutoff)})')
        if old_uids:
            _mark_seen(mail, old_uids)
            logger.info(f"[SKIP_OLD] Marked {len(old_uids)} email(s) from before {cutoff} as read in {folder_name}")
    except imaplib.IMAP4.abort:
        raise  # connection lost
    except imaplib.IMAP4.error as e:
        logger.warning(f"Could not mark old emails as read in {folder_name}: {e}")


def fetch_unread_emails() -> list[tuple[email.message.Message, str, str, str]]:
    """
    Connects to Gmail via IMAP, fetches unread emails from configured folders,
    and returns a list of (parsed email message, source platform, IMAP UID, folder name) tuples.
    Supports ImmoScout24, WG-Gesucht, and immobilie1 alert folders.
    Emails older than EMAIL_MAX_AGE_DAYS are marked as read and not returned. The
    returned ones stay unread until mark_emails_read() is called.
    Returns: list of (email.message.Message, str, str, str) where:
      - email.message.Message: parsed email
      - str (source): 'immoscout24', 'wggesucht', or 'immobilie1'
      - str (uid): IMAP message UID
      - str (folder): folder name
    """
    logger.info(f"Connecting to {config.IMAP_HOST}...")

    # Define folders to check
    folders_to_check = [
        (config.IMAP_FOLDER, 'immoscout24'),
    ]
    if config.IMAP_WGGESUCHT_FOLDER:
        folders_to_check.append((config.IMAP_WGGESUCHT_FOLDER, 'wggesucht'))
    if config.IMAP_IMMOBILIE1_FOLDER:
        folders_to_check.append((config.IMAP_IMMOBILIE1_FOLDER, 'immobilie1'))

    # Create a secure SSL context
    context = ssl.create_default_context()

    try:
        # Connect to the server
        mail = imaplib.IMAP4_SSL(config.IMAP_HOST, 993, ssl_context=context, timeout=60)

        # Login
        mail.login(config.IMAP_USER, config.IMAP_PASS)

        emails = []

        for folder_name, source in folders_to_check:
            # Select the folder
            status, data = mail.select(folder_name)
            if status != 'OK':
                logger.warning(f"Could not select folder {folder_name}: {data}")
                continue

            criteria = 'UNSEEN'
            if config.EMAIL_MAX_AGE_DAYS > 0:
                cutoff = date.today() - timedelta(days=config.EMAIL_MAX_AGE_DAYS)
                _skip_old_emails(mail, folder_name, cutoff)
                criteria = f'(UNSEEN SINCE {_imap_date(cutoff)})'

            try:
                uids = _search_uids(mail, criteria)
            except imaplib.IMAP4.abort:
                raise  # connection lost
            except imaplib.IMAP4.error as e:
                logger.warning(f"Error searching for unread messages in {folder_name}: {e}")
                continue
            logger.info(f"Found {len(uids)} unread email(s) in {folder_name} ({source}).")

            for uid in uids:
                # PEEK leaves the email unread, so it isn't lost if the bot stops
                # before the listings in it have been processed.
                status, data = mail.uid('FETCH', uid, '(BODY.PEEK[])')
                if status != 'OK' or not data or not isinstance(data[0], tuple):
                    logger.warning(f"Failed to fetch message UID {uid} from {folder_name}")
                    continue

                # Parse the email content
                msg = BytesParser(policy=policy.default).parsebytes(data[0][1])
                emails.append((msg, source, uid, folder_name))

        mail.logout()
        return emails

    except Exception as e:
        logger.exception(f"An error occurred during email fetching: {e}")
        return []

def mark_emails_read(uids_by_folder: dict[str, list[str]]) -> None:
    """Open a fresh IMAP connection and mark the given message UIDs as Seen."""
    if not uids_by_folder:
        return
    try:
        context = ssl.create_default_context()
        mail = imaplib.IMAP4_SSL(config.IMAP_HOST, 993, ssl_context=context, timeout=60)
        mail.login(config.IMAP_USER, config.IMAP_PASS)
        for folder, uids in uids_by_folder.items():
            mail.select(folder)
            _mark_seen(mail, uids)
            logger.info(f"Marked {len(uids)} email(s) as read in {folder}")
        mail.logout()
    except Exception as e:
        logger.warning(f"Failed to mark emails as read: {e}")


if __name__ == "__main__":
    # Test block
    unread_emails = fetch_unread_emails()
    if unread_emails:
        print("\nUnread alerts found:")
        for i, (msg, source, uid, folder) in enumerate(unread_emails, 1):
            print(f"{i}. Subject: {msg['subject']} (UID: {uid}, Folder: {folder})")
    else:
        print("\nNo unread alerts found.")
