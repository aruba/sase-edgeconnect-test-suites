from api.appliancemanager.appliancemgmt import ApplianceMgmt
from api.common.appliancerestsession import applianceGet, RestURL
import time

class NetFlow(ApplianceMgmt):
    def __init__(self):
        super(NetFlow, self).__init__(["Administration", "Flow Export"])
        self.ens = self.be.el['vxoa_admin_netflow']
        time.sleep(3)
        self.tb(index=self.ens['table hdr_clt'])
        
    def parseNetFlowRest(self, other_app='no'):
        """
        Return the NetFlow rest data as a dict
        """
        rest_data = applianceGet(RestURL.NETFLOW, other_app)
        result = {}
        result['Flow Exporting Enabled'] = rest_data['enable']
        result['Active Flow Timeout'] = str(rest_data['active_timeout'])
        result['WAN Tx'] = rest_data['if_wan_tx']
        result['WAN Rx'] = rest_data['if_wan_rx']
        result['LAN Tx'] = rest_data['if_lan_tx']
        result['LAN Rx'] = rest_data['if_lan_rx']
        tmp = [[rest_data['ipaddr1'], str(rest_data['port1'])],
               [rest_data['ipaddr2'], str(rest_data['port2'])]]
        result['Collectors'] = [x for x in tmp if x[0]!='0.0.0.0' or x[1]!='2055']
        return result
    
