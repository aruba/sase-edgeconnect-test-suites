from .report import TabReport
from api.common.appliancerestsession import applianceGet,RestURL
import logging
logger=logging.getLogger(__name__)

class TunnelsTab(TabReport):
    """
    Load Tunnels tab from UI
    """
    def __init__(self,default_view='Underlay'):
        super(TunnelsTab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_tunnels']]
        self.el = self.be.el['gms_tunnels']
        self.tb(index=self.el['table appliance_name'])
        self.default_view = default_view
        if default_view == 'Underlay':
            self.rest = RestURL.TUNNELS
        elif default_view == 'Passthrough':
            self.rest = RestURL.THIRD_PARTY_TUNNELS_CONFIG
        else:#'Overlay'
            self.rest = RestURL.THIRD_PARTY_TUNNELS_CONFIG

    def parseRest(self, rest):
        if self.default_view== 'Underlay':
            return self.parseUnderlayRest(rest)
        elif self.default_view == 'Passthrough':
            return self.parsePassthroughRest(rest)
        else:
            return self.parseOverlayRest(rest)

    def parseUnderlayRest(self, rest):
        results = []
        for t in list(rest.keys()):
            if t in ['default', 'pass-through', 'pass-through-unshaped']: continue
            mode = 'ipsec' if rest[t]['ipsec_enable'] else rest[t]['mode']
            results.append([rest[t]['alias'],rest[t]['admin'], str(rest[t]['mtu'])+"(Auto)", rest[t]['source'], rest[t]['destination'],str(rest[t]['max_bw'])+"(Auto)", mode,''])
        return results

    def parsePassthroughRest(self, rest):
        results = []
        status_rest = applianceGet(RestURL.THIRD_PARTY_TUNNELS_STATE)
        logger.info("status_rest====: %s" % status_rest)
        for t in list(rest.keys()):
            logger.info("t====: %s" % t)
            status = status_rest[t]['oper']
            logger.info("status====: %s" % status)
            results.append([rest[t]['alias'],status.lower(), rest[t]['source'], rest[t]['destination'], rest[t]['mode'], rest[t]['nat_mode'], rest[t]['peername'], str(rest[t]['max_bw'])])
        return results

    def parseOverlayRest(self, rest):
        results = []
        return results