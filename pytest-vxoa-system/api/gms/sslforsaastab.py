from .report import TabReport
from api.common.appliancerestsession import RestURL

class SslforsaasTab(TabReport):
    def __init__(self):
        super(SslforsaasTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_ssl_for_saas']]
        self.el = self.be.el['gms_sslforsaas_tab']
        self.rest = RestURL.SSLSUBSTITUTECERT
    
    def parseRest(self, rest_data):
        results = []
        if rest_data['enable']['config']['cert-substitution'] == True:
            if rest_data['enable']['config']['builtin_signing'] == False:
                for key in list(rest_data['sslcert']['signing'].keys()):
                    if rest_data['sslcert']['signing'][key]['subject'] != 'Ecorg SSL Proxy':
                        results.append(['Yes',rest_data['sslcert']['signing'][key]['issuer'], rest_data['sslcert']['signing'][key]['subject'], rest_data['sslcert']['signing'][key]['valid_to'].replace("  "," ")])
            else:
                results.append(['Yes','Ecorg','',''])
        else:
            results.append(['No','','',''])
        return results
             
