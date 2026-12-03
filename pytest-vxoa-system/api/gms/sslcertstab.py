from .report import TabReport
from api.common.appliancerestsession import RestURL

class SslCertsTab(TabReport):
    def __init__(self):
        super(SslCertsTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_ssl_cert']]
        self.el = self.be.el['gms_sslcerts_tab']
        self.rest = RestURL.SSLCERTS
    
    def parseRest(self, rest_data):
        results = []
        if 'host' in rest_data['state']:
            for key,val in list(rest_data['state']['host'].items()):
                results.append([val['issuer'], val['subject'], val['valid_to'].replace("  "," ")])
        return results
