from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import RestURL

class FlowRedirection(ApplianceMgmt):
    def __init__(self):
        super(FlowRedirection, self).__init__(["Configuration", "Flow Redirection"])
        self.el = self.be.el['vxoa_conf_flow_redirection']
        self.tb(index=self.el['table peer_ip'])
        self.rest = RestURL.FLOW_REDIRECTION_CONFIG
    
    def parseRest(self, rest_data):
        results = {}
        results[self.el['checkbox def_enable']] = rest_data['flow_redir']
        results[self.el['inputbox def_wait_time']] = rest_data['wait_time']
        results[self.el['select def_interface']] = rest_data['interface']
        
        peer_tb = []
        for data in rest_data['peerIPStatusList']:
            peer_tb.append([data['peerIP'],data['peerIPState']])
        results['table'] = peer_tb
        return results
        
