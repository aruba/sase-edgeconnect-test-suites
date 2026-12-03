from .report import TabReport
from api.common.appliancerestsession import RestURL

class BgpTab(TabReport):
    """
    Load bgp tab from UI
    """
    def __init__(self, default_view='Summary'):
        super(BgpTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_bgp']]
        self.el = self.be.el['gms_bgp_tab']
        self.tb(index=self.el['table appliance_name'])
        self.default_view = default_view
        if default_view == 'Summary':
            self.rest = RestURL.BGP_CONFIG
        elif default_view == 'Peers':
            self.rest = RestURL.BGP_CONFIG_NEIGHBOR
        else:
            pass

    def parseRest(self, rest_data):
        results = []
        if self.default_view == 'Peers':
            for data in list(rest_data.values()):
                 results.append([str(data['self']), str(data['remote_as']), str(data['type']), str(data['loc_pref']), str(data['med']), str(data['import_rtes']).lower(), str(data['as_prepend']), str(data['ka']), str(data['hold'])])
        elif self.default_view == 'Summary':
	        results.append(['Yes' if rest_data['enable']==True else 'No', str(rest_data['asn']), str(rest_data['rtr_id'])])
        else:
            pass
        return results