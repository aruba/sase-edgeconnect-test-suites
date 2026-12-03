from .report import TabReport
from api.common.appliancerestsession import RestURL

class ReachabilityTab(TabReport):
    """
    Load Reachability tab from UI
    """
    def __init__(self, default_view=True):
        super(ReachabilityTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_reachability']]
        self.default_view = default_view
        if default_view:
            self.el = self.be.el['gms_reachability_gms2app']
        else:
            self.el = self.be.el['gms_reachability_app2gms']
            self.rest = RestURL.GMS_REACHABILITY
        self.tb(index=self.el['table appliance_name'])
    
    def parseRest(self, rest_data):
        results = []
        for ip in list(rest_data.keys()):
            results.append([ip, rest_data[ip]['rest'], rest_data[ip]['ssh'], rest_data[ip]['https'], rest_data[ip]['webSocket']])
        return results
