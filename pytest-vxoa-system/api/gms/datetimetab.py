from .report import TabReport
from api.common.appliancerestsession import RestURL
import logging
logger=logging.getLogger(__name__)

class DateTimeTab(TabReport):
    """
    Load DateTime tab from UI
    """
    def __init__(self):
        super(DateTimeTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_datetime']]
        self.el = self.be.el['gms_datetime']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.DATETIME

    def parseRest(self, rest_data):
        ret = []
        ntp_server = ''
        ntp =''
        logger.info("rest_data====: %s" % rest_data)
        if len(list(rest_data['ntp']['server']['address'].keys()))>=1:
            for key in list(rest_data['ntp']['server']['address'].keys()):
                ntp = key+'(Version '+ str(rest_data['ntp']['server']['address'][key]['version']) + ')'
                logger.info("ntp====: %s" % ntp)
                ntp_server += ntp+','
        if rest_data['ntp']['enable']:
            enable = 'Yes'
        else:
            enable = 'No'
        ret.append([rest_data['timeTmp']['zone'], enable,ntp_server.rstrip(',')])
        logger.info("ret====: %s" % ret)
        return ret