from .report import TabReport
from api.common.appliancerestsession import RestURL

class RoutesTab(TabReport):
    """
    Load Routes tab from UI
    """
    def __init__(self):
        super(RoutesTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_routes']]
        self.el = self.be.el['gms_routes']
        self.tb_mgmt = self.tb(table=self.el['text mgmt'])
        self.tb_wan = self.tb(table=self.el['text wan'])
        self.tb_lan = self.tb(table=self.el['text lan'])
        self.rest = RestURL.NETWORK_ROUTES
    
    def parseRest(self, rest_data):
        """
        Return: lists of routes entries
        """
        results = {self.el['text mgmt']:[], self.el['text wan']:[], self.el['text lan']:[], 
                   'mgmtIfs':[], 'lanIfs':[], 'wanIfs':[]}
        for data in rest_data['mgmt']:
            results[self.el['text mgmt']].append([data['prefix'], data['nexthop'], 
            data['ifname'], data['source'], '' if data['metric'] == 0 else str(data['metric'])])
        for data in rest_data['wan']:
            results[self.el['text wan']].append([data['nexthop'], data['ifname']])
        for data in rest_data['lan']:
            intf = data['intf'] if len(rest_data['lanIfs']) >= 2 else rest_data['lanIfs'][0]['ifname']
            results[self.el['text lan']].append([data['prefix'], data['nexthop'], intf, str(data['metric'])])
        for data in rest_data['mgmtIfs']:
            results['mgmtIfs'].append(data['ifname'])
        for data in rest_data['lanIfs']:
            results['lanIfs'].append(data['ifname'])
        for data in rest_data['wan']:
            results['wanIfs'].append(data['ifname'])
        return results
        
