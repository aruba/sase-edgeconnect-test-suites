from .report import TabReport
from api.common.appliancerestsession import RestURL

class VRRPTab(TabReport):
    def __init__(self):
        super(VRRPTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_vrrp']]
        self.el = self.be.el['gms_vrrp_tab']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.VRRP
    
    def parseRest(self, rest):
        results = []
        for entry in rest:
            preempt = 'Yes' if entry['preempt'] else 'No'
            vipowner = 'Yes' if entry['vipowner'] else 'No'
            results.append([str(entry['groupId']),entry['interface'],entry['mode'],entry['enable'],entry['vipaddr'],str(entry['adv_timer']),str(entry['priority']),preempt,entry['masterip'],entry['vmac'],str(entry['master_transitions']),vipowner])
        return results
