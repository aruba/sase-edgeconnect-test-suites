import logging, time, re
import imaplib, email

def loginIMAP(server, account, password):
    """
    Login IMAP server
    server: IMAP server name
    account: email account
    password: email password
    return: IMAP4 instance or None 
    """
    try:
        imap4 = imaplib.IMAP4(server)
    except Exception as e:
        logging.info("Error opening IMAP connection: %s" % e)
        return None
    try:
        imap4.login(account, password)
        imap4.select("INBOX")
    except Exception as e:
        logging.info("Login error: %s" % e)
        return None
    return imap4

def searchMail(imap4, *criterion):
    """
    Search mail with specific criterion
    imap4: imap4 instance
    *criterion: criterions(0 or more), e.g. 'UNSEEN', '(From 'gms')', '(Subject "bug")' ...
    return: a list of mail number
    """
    typ, mail = imap4.search(None, "ALL", *criterion)
    if typ == 'OK':
        return mail[0].split()

def hasNewMail(imap4, loops=120, interval=5):
    """
    Detect if there's new mail
    imap4: imap4 instance
    loops: times to check, default is 120
    interval: time interval, default is 5 seconds
    return: True/False
    """
    for i in range(loops):
        if searchMail(imap4, 'UNSEEN'):
            return True
        else:
            time.sleep(interval)
    return False

def readMail(imap4, mail):
    """
    Get the mails from the mail server for the specific account
    imap4: imap4 instance
    mail_list: a list of email number
    return: mail content
    """
    content = {}
    typ, data = imap4.fetch(mail, '(RFC822)')
    msg = email.message_from_string(data[0][1])
    content['to'] = msg['to']
    content['from'] = msg['from']
    content['date'] = msg['date']
    content['subject'] = msg['subject']
    content['attachment'] = []
    for part in msg.walk():
        if part.is_multipart():
            continue
        if 'text' in part['content-type']:
            temp = part.get_payload().split()
            temp = ' '.join(temp)
            s = re.compile("=20")
            temp = s.sub('', temp)
            s = re.compile("= ?")
            temp = s.sub('', temp)
            content['body'] = temp
        else:
            content['attachment'].append(part.get_filename())
    logging.info("Email details: %s" % content)
    return content

def logoutIMAP(imap4):
    """
    Logout IMAP server
    imap4: imap4 instance
    """
    try:
        typ1, msg = imap4.close()
        logging.info("%s" % msg)
        typ2, msg = imap4.logout()
        logging.info("%s" % msg)
    except Exception as e:
        logging.info("Logout error: %s" % e)
