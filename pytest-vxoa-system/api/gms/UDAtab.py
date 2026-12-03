from .report import TabReport
from api.common.appliancerestsession import RestURL

class UDATab(TabReport):
    """
    Operations on 'User Defined Applications' tab in GMS.
    """
    def __init__(self):
        super(UDATab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_uda']]
        self.el = self.be.el['gms_uda_tab']
        self.tb(index=self.el['table priority'])
        self.rest = RestURL.USER_APPS
    
    def parseRest(self, rest_data):
        results = []
        attr = ['self', 'name', 'proto', 'src_ip_range', 'dst_ip_range', 'src_port_range', 'dst_port_range', 'dscp', 'vlan']
        if rest_data:
            for pri in list(rest_data.keys()):
                results.append([str(rest_data[pri][x]) for x in attr])
        return results
            
