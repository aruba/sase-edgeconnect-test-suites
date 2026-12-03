import logging
import time
from session import Session, ExceptionPxssh, LoginFailureException
logger = logging.getLogger(__name__)

class paloAltoTools(Session):
    def __init__(self,session,logfile=None):
        Session.__init__(self,session,logfile)

    def connect(self, session):
        gotExc = 0
        try:
            logger.info(getTimestamp() +": Trying to log in to PaloAlto Cloud Service:" + str(self.session['mgmt_addr']))
            self.login(self.session['mgmt_addr'], self.session['login'], self.session['password'], auto_prompt_reset=False, login_timeout=10, terminal_type='dumb')
        except ExceptionPxssh as e:
            logger.error(getTimestamp() + ": login failed: %s" % str(e))
            gotExc = 1
        except:
            logger.error(getTimestamp() + ": login failed due to unknown error")
            gotExc = 1
        finally:
            if gotExc:
                raise LoginFailureException("Unable to login to: " + str(self.session['mgmt_addr']))

        self.PROMPT = "admin@Panorama[>#]\s*"
        self.setwinsize(2048,2048) # prevent paging for less etc
        self.prompt(1)

    def execute(self, cmd, timeout=1):
        response = None
        response_len = 0
        logger.info("*****Execute command: %s." % cmd)
        self.sendline(cmd+'\r')
        while self.prompt(timeout):
            if len(self.before) > response_len:
                response_len = len(self.before)
                response = self.before

        if (response.startswith(cmd)):
            response = response[len(cmd):]
        # remove leading and trailing newlines
        response = response.strip()
        logger.info("     Response: %s." % response)
        return response

def getTimestamp():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())