from .report import TabReport
from api.common.appliancerestsession import RestURL

class DnsTab(TabReport):
    def __init__(self):
        super(DnsTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_dns']]
        self.el = self.be.el['gms_dns']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.DNS
        
    def parseRest(self, rest_data):
        results = []
        for n in range(1,4):
            addr = rest_data['nameserver'][str(n)]['address'] if str(n) in rest_data['nameserver'] else ''
            results.append(addr)
        domain = []
        if 'domain_search' in rest_data:
            for n in sorted(rest_data['domain_search'].keys()):
                domain.append(rest_data['domain_search'][n]['domainname'])
        results.append(', '.join(domain))
        return [results]
