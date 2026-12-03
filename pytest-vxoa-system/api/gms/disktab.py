from .report import TabReport
from api.common.appliancerestsession import RestURL

class DiskTab(TabReport):
    """
    Load disk tab from UI
    """
    def __init__(self):
        super(DiskTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link administration'],self.be.el['gms_main_menu']['link tabs_disks']]
        self.el = self.be.el['gms_disk_management']
        self.rest = RestURL.DISKS
        
    def parseRest(self, rest_dict):
        result = []
        for num in list(rest_dict['disks'].keys()):
            result.append([rest_dict['disks'][num]['self'], '' if rest_dict['disks'][num]['pair']==-1 else str(rest_dict['disks'][num]['pair']),
                           rest_dict['disks'][num]['status'], str(rest_dict['disks'][num]['size']), rest_dict['disks'][num]['serial_num'], 'Yes' if rest_dict['disks'][num]['is_removable'] else 'No'])
        return result
