from .report import TabReport
from api.common.appliancerestsession import RestURL

class AppGroupsTab(TabReport):
    """
    Load Application Groups tab from UI
    """
    def __init__(self):
        super(AppGroupsTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_app_groups']]
        self.el = self.be.el['gms_app_groups_tab']
        self.tb(index=self.el['table appliance_name'])
        self.rest = RestURL.USER_APP_GROUPS
    
    def parseRest(self, rest_dict):
        """
        rest_dict: {groupname1: {'app1':'app1','app2':'app2'...},
                    
                    groupname2: {'app1':'app1','app2':'app2'...},
                    ......
                    }
        return: list of lists, [[groupname1,'app1,app2,...'], [groupname2,'app1,app2,...']...]
        """
        result = []
        for grp in list(rest_dict.keys()):
            result.append([grp,', '.join(sorted(rest_dict[grp].values()))])
        return result
