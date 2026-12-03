import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.TCP,
    pytest.mark.test_TCP_flow_export_for_Underlay_case2
]

class TestTCPflowexportforUnderlaycase2(FlowExport,TestCase):
    """
    VXOA-: 
    author: Natasha


    verify following fields for TCP Traffic.
    protocol type,IP class of service,application name, destination IP
    source IP,packet count, ingress and egress interface
    Case2:
    1.Make sure that ecvA sends the TCP traffic from TGA to TGB
    using underlay tunnel using route policy and ecvB also sends from TGB to TGA using underlay tunnel using route map
    2. TCP from TGA to TGB and make sure that Make sure that interface id is as below
    TGA-TGB [outbound] record1 - InputInt is lan0, OutputInt is 0
    TGA-TGB [outbound] record2 - InputInt is 0, OutputInt is wan0
    TGB-TGA [Inbound] record1 - InputInt is 0, OutputInt is lan0
    TGA-TGB [Inbound] record2 - InputInt is wan0, OutputInt is 0"
    """
    def init(self):
       pass

    def test_TCP_flow_export_for_Underlay_case2(self):

        tunnel_mpls_ecva = "to_%s_MPLS1-MPLS1" % (self.sps[1]['name'])
        tunnel_mpls_ecvb = "to_%s_MPLS1-MPLS1" % (self.sps[0]['name'])

        self.step.genStep("creating Route Policies for App1 and App2")
        self.addpolicyroute(sp=self.sps[0], spsession=self.spsession, tunnel=tunnel_mpls_ecva)
        self.addpolicyroute(sp=self.sps[1], spsession=self.spbsession, tunnel=tunnel_mpls_ecvb)
        self.sendTrafficAndGetRestFlows(traffic_type='tcp_tunnel')
        flowdetails = self.flowdetails
        RestFlowDict = [{'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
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
                    'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                    'cflow.tos': '0x00000000',
                    'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                    'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                    'cflow.packets': flowdetails['General']['Stats']['Outbound WAN pkts'],
                    'cflow.octets':  flowdetails['General']['Stats']['Outbound WAN bytes'],
                    'cflow.inputint': '0',
                    'cflow.outputint':self.interface['wan0']
                    },

                    {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                     'cflow.tos': '0x00000000',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound WAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound WAN bytes'],
                     'cflow.inputint': self.interface['wan0'],
                     'cflow.outputint': '0'
                    },
                    {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                     'cflow.tos': '0x00000000',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound LAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound LAN bytes'],
                     'cflow.inputint': '0',
                     'cflow.outputint': self.interface[flowdetails['General']['Route']['Ingress interface']]
                    }

                    ]

        self.verify_flow_export(RestFlowDict,traffic_type='tcp_tunnel', temp_id='id=256')

    def tearDown(self):
        self.step.genStep('Restore all settings.')
        self.remove_netFlow_SP1()
        clearAllTgInfos(self.tgs)
        self.spsession.close()
        self.spbsession.close()
        self.spsession_shell.close()
        self.deleteMultiSpsRoutePoliciesByRest(self.sps[0])
        self.deleteMultiSpsRoutePoliciesByRest(self.sps[1])



