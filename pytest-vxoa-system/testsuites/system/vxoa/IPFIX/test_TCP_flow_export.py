import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.test_TCP_flow_export
]

class TestTCPflowexport(FlowExport,TestCase):

    """
    VXOA-: 
    author: <redacted-email>
    verify following fields for TCP Traffic:
    protocol type,IP class of service,application name, destination IP
    source IP,packet count,tmeplate ID, ingress and egress interface
    """

    def init(self):
        pass


    def test_TCP_flow_export(self):
        self.sendTrafficAndGetRestFlows(traffic_type='tcp_tunnel')
        #Expected flows
        flowdetails = self.flowdetails
        RestFlowDict = [{'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol']=='tcp' else 'tcp'),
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
                    'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                    'cflow.appl_name': flowdetails['AVC/DNS']['Application']['Application'],
                    'cflow.tos': '0x00000000',
                    'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                    'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                    'cflow.packets': flowdetails['General']['Stats']['Outbound WAN pkts'],
                    'cflow.octets':  flowdetails['General']['Stats']['Outbound WAN bytes'],
                    'cflow.inputint': '0',
                    'cflow.outputint':self.interface['sp_wan']
                    },

                    {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': flowdetails['AVC/DNS']['Application']['Application'],
                     'cflow.tos': '0x00000000',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound WAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound WAN bytes'],
                     'cflow.inputint': self.interface['sp_wan'],
                     'cflow.outputint': '0'
                    },
                    {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': flowdetails['AVC/DNS']['Application']['Application'],
                     'cflow.tos': '0x00000000',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound LAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound LAN bytes'],
                     'cflow.inputint': '0',
                     'cflow.outputint': self.interface[flowdetails['General']['Route']['Ingress interface']]
                    }

                    ]

        self.verify_flow_export(expectedFlowDict=RestFlowDict,traffic_type='tcp_tunnel',temp_id ='id=256')


