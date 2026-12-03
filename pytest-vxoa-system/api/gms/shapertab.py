from .report import TabReport
from api.common.appliancerestsession import RestURL

class ShaperTab(TabReport):
    def __init__(self,default_view=True):
        super(ShaperTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_sta_shaper']]
        self.default_view = default_view
        self.el = self.be.el['gms_shaper_tab']
        if default_view:
            self.rest = RestURL.SHAPERS
        else:
            self.rest = RestURL.SHAPERS_INBOUND
        self.tb(index=self.el['table traffic_id'])
        
    def parseRest(self, rest_data):
        results = []
        for shaper_name in list(rest_data.keys()):
            if shaper_name == 'default' or 'max_bw' not in list(rest_data[shaper_name].keys()): continue
            max_bw = str(rest_data[shaper_name]['max_bw'])
            for key,val in list(rest_data[shaper_name]["traffic-class"].items()):
                results.append([shaper_name,max_bw,key,val['name'],str(val['priority']),str(val['min_bw']),str(val['excess']),str(val['max_bw']),str(val['max_wait']),str(val['flow_limit']), 'Yes' if rest_data[shaper_name]['enable'] else ''])
        return results
