from .report import TabReport
from api.common.appliancerestsession import RestURL

class SslCaCertsTab(TabReport):
    def __init__(self):
        super(SslCaCertsTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_ssl_cacert']]
        self.el = self.be.el['gms_sslcacerts_tab']
        self.rest = RestURL.SSLCACERTS
    
    def parseRest(self, rest_data):
        ret = []
        if 'auth' in rest_data:
            for key in list(rest_data['auth'].keys()):
                ret.append([rest_data['auth'][key]['issuer'], rest_data['auth'][key]['subject'], rest_data['auth'][key]['valid_to'].replace("  "," ")])
        return ret
