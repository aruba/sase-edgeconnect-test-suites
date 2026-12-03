from .report import TabReport
from api.common.appliancerestsession import RestURL

class ACLSTab(TabReport):
    """
    Load Access Lists tab from UI
    """
    def __init__(self):
        super(ACLSTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_acl']]
        self.el = self.be.el['gms_access_lists']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.ACLS
        
    def parseRest(self, rest):
        results = []
        for map_name in list(rest.keys()):
            for rule in list(rest[map_name]['entry'].values()):
                desc = self.parseMatchCriteria(rule)
                permit = 'permit' if rule['permit'] else 'deny'
                results.append([map_name, str(rule['self']), desc, permit, rule['comment']])
        return results
