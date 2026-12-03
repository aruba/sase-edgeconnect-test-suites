import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.test_UDP_flow_export
]

class TestUDPflowexport(FlowExport,TestCase):
    """
    VXOA-: 
    author: Natasha


    verify follwing fields for udp tunnel Traffic:
    protocol type,IP class of service,application name, destination IP
    source IP,packet count,Template ID, ingress and egress interface


    """
    def init(self):
        pass


    def test_UDP_flow_export(self):
        self.sendTrafficAndGetRestFlows(traffic_type='udp_tunnel')
        #Expected flows
        flowdetails = self.flowdetails
        RestFlowDict = [{'cflow.protocol': ('17' if flowdetails['AVC/DNS']['Application']['Protocol']=='udp' else 'udp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']),
                     'cflow.tos': '0x00000000',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Outbound LAN pkts'],
                     'cflow.octets' : flowdetails['General']['Stats']['Outbound LAN bytes'],
                     'cflow.outputint': '0',
                     'cflow.inputint': self.interface[flowdetails['General']['Route']['Ingress interface']]
                     },
                    {
                    'cflow.protocol': ('17' if flowdetails['AVC/DNS']['Application']['Protocol']=='udp' else 'udp'),
                    'cflow.appl_name': flowdetails['AVC/DNS']['Application']['Application'],
                    'cflow.tos': '0x00000000',
                    'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                    'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                    'cflow.packets': flowdetails['General']['Stats']['Outbound WAN pkts'],
                    'cflow.octets':  flowdetails['General']['Stats']['Outbound WAN bytes'],
                    'cflow.inputint': '0',
                    'cflow.outputint':self.interface['sp_wan']
                    }
                    ]

        self.verify_flow_export(expectedFlowDict=RestFlowDict,traffic_type='udp_tunnel',temp_id ='id=512')


