from .report import TabReport
from api.common.appliancerestsession import RestURL

class Pppoetab(TabReport):
    def __init__(self):
        super(Pppoetab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_pppoe']]
        self.el = self.be.el['gms_conf_pppoe']
        self.tb(index=self.el['table appliance_name'])
        self.rest= RestURL.PPPOE_CONFIG

    def parseRest(self, rest):
        results = []
        self_ppp = rest['ppp0']['self']
        eth = rest['ppp0']['ETH']
        results.append([self_ppp,eth])
        #ogger.info("ppp: %s" % results)
        return results