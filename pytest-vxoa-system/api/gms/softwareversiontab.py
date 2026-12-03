from .report import TabReport
from api.common.appliancerestsession import RestURL

class SoftwareVersionTab(TabReport):
    """
    Load software version tab from UI
    """
    def __init__(self):
        super(SoftwareVersionTab, self).__init__()
        self.el = self.be.el['gms_software_version']
        self.tb(index=self.el['table appliance_name'])
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_software_version']]
        self.rest = RestURL.SOFTWARE_VERSIONS
    
    def parseRest(self, data):
        results = []
        ui_dict = {True: 'Yes', False: 'No'}
        results.append([data[0]['build_version'], data[0]['build_time'], ui_dict[data[0]['active']], ui_dict[data[0]['next_boot']],
                        data[1]['build_version'], data[1]['build_time'], ui_dict[data[1]['active']], ui_dict[data[1]['next_boot']]])
        return results
