from .report import TabReport
from api.common.appliancerestsession import RestURL,applianceGet
import time

class Licensestab(TabReport):
    def __init__(self):
        super(Licensestab, self).__init__()
        self.el = self.be.el['gms_licenses_tab']
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_licenses']]
        self.rest = RestURL.LICENSE

    def parseRest(self, rest_data):
        results = []
        if rest_data['endDate'] == "":
            enddate = ''
        else:
            enddate =rest_data['endDate']
        get_time = time.strftime('%d-%b-%y %H:%M:%S',time.localtime(rest_data['startDate']))
        results.append([rest_data['model'],rest_data['serial'],get_time,enddate])
        return results
        
