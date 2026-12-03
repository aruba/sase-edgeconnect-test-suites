from .report import TabReport
from api.common.appliancerestsession import RestURL

class PeerPrioritytab(TabReport):
    def __init__(self):
        super(PeerPrioritytab, self).__init__()
        self.menu_nav = [self.be.el['gms_main_menu']['link configuration'],self.be.el['gms_main_menu']['link tabs_peer_priority']]
        self.el = self.be.el['gms_conf_peer_priority']
        self.tb(index=self.el['table appliance_name'])
        self.rest= RestURL.PEER_PRIORITY

    def parseRest(self, rest):
        results = []
        for entry in list(rest['peerlist'].values()):
            peer_name = entry['self']
            weight = str(entry['peer_weight'])
            results.append([peer_name,weight])
        return results