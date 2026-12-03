import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.TCP,
    pytest.mark.test_TCP_flow_export_for_PassthrougTunnel
]

class TestTCPflowexportforPassthrougTunnel(FlowExport,TestCase):
    """
    VXOA-: 
    author: Natasha


    verify following fields for TCP passthrough tunnel Traffic:
    protocol type,IP class of service,application name, destination IP
    source IP,packet count,template id, ingress and egress interface

    """
    def init(self):
        pass

    def test_TCP_flow_export_for_PassthrougTunnel(self):

        self.sendTrafficAndGetRestFlows(traffic_type='tcp_passthroughtunnel')
        flowdetails = self.flowdetails
        RestFlowDict = [{'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                     'cflow.tos': '0x00000000',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Outbound LAN pkts'],
                     'cflow.octets' : flowdetails['General']['Stats']['Outbound LAN bytes'],
                     'cflow.outputint': '0',
                     'cflow.inputint': self.interface[flowdetails['General']['Route']['Ingress interface']],
                     'cflow.flow_id': flowdetails['General']['Stats']['Flow ID']
                     },
                    {
                    'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                    'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                    'cflow.tos': '0x00000000',
                    'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                    'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                    'cflow.packets': flowdetails['General']['Stats']['Outbound WAN pkts'],
                    'cflow.octets':  flowdetails['General']['Stats']['Outbound WAN bytes'],
                    'cflow.inputint': '0',
                    'cflow.outputint':self.interface['wan1'],
                    'cflow.flow_id': flowdetails['General']['Stats']['Flow ID']
                    },

                    {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                     'cflow.tos': '0x00000080',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound WAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound WAN bytes'],
                     'cflow.inputint': self.interface['wan1'],
                     'cflow.outputint': '0',
                     'cflow.flow_id': flowdetails['General']['Stats']['Flow ID']
                    },

                    {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                     'cflow.tos': '0x00000080',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound LAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound LAN bytes'],
                     'cflow.inputint': '0',
                     'cflow.outputint': self.interface[flowdetails['General']['Route']['Ingress interface']],
                     'cflow.flow_id': flowdetails['General']['Stats']['Flow ID']
                    }

                    ]

        self.verify_flow_export(expectedFlowDict=RestFlowDict, traffic_type='tcp_passthroughtunnel', temp_id='id=256')



