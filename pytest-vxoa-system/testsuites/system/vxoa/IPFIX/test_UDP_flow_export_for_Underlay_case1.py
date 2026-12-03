import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.test_UDP_flow_export_for_Underlay_case1
]

class TestICMPflowexportforUnderlaycase1(FlowExport,TestCase):
    """
    VXOA-: 
    author: <redacted-email>


    verify following fields for UDP.
    protocol type,IP class of service,application name, destination IP
    source IP,packet count,Template ID, ingress and egress interface
    Case1:
    1.Make sure that ecvA sends the UDP traffic from TGA to TGB
    using underlay tunnel using route policy.
    2. iperf with  TGA as client and TGB as server port as 54665
     make sure that Make sure that interface id is as below
    TGA-TGB [outbound] record1 - InputInt is lan0, OutputInt is 0
    TGA-TGB [outbound] record2 - InputInt is 0, OutputInt is wan0
    """
    def init(self):
       pass

    def test_UDP_flow_export_for_Underlay_case1(self):
        tunnel_mpls_ecva = "to_%s_MPLS1-MPLS1" % (self.sps[1]['name'])
        tunnel_mpls_ecvb = "to_%s_MPLS1-MPLS1" % (self.sps[0]['name'])

        self.step.genStep("creating Route Policies for App1 and App2")
        self.addpolicyroute(sp=self.sps[0], spsession=self.spsession, tunnel=tunnel_mpls_ecva)
        self.addpolicyroute(sp=self.sps[1], spsession=self.spbsession, tunnel=tunnel_mpls_ecvb)

        self.sendTrafficAndGetRestFlows(traffic_type='udp_tunnel')
        flowdetails = self.flowdetails
        RestFlowDict = [{'cflow.protocol': ('17' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'udp' else 'udp'),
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
                    'cflow.protocol': ('17' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'udp' else 'udp'),
                    'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                    'cflow.tos': '0x00000000',
                    'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                    'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                    'cflow.packets': flowdetails['General']['Stats']['Outbound WAN pkts'],
                    'cflow.octets':  flowdetails['General']['Stats']['Outbound WAN bytes'],
                    'cflow.inputint': '0',
                    'cflow.outputint':self.interface['wan0']
                    }
                    ]

        self.verify_flow_export(RestFlowDict,traffic_type='udp_tunnel', temp_id='id=512')

    def tearDown(self):
        self.step.genStep('Restore all settings.')
        self.remove_netFlow_SP1()
        clearAllTgInfos(self.tgs)
        self.spsession.close()
        self.spbsession.close()
        self.spsession_shell.close()
        self.deleteMultiSpsRoutePoliciesByRest(self.sps[0])
        self.deleteMultiSpsRoutePoliciesByRest(self.sps[1])



