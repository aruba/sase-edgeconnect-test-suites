import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.TCP,
    pytest.mark.test_TCP_flow_export_with_FWZ_Enabled
]

class TestTCPflowexportwithFWZEnabled(FlowExport,TestCase):
    """
    VXOA-: 
    author: <redacted-email>
   'Application delay(AD)' ,'Server Response time(RT)' and 'Network To Server Delay (SND)' values should be populated in 'Application performance' tab  for TCP traffic flow .

    """
    def init(self):
        self.params =  {
                "active_timeout": 1,
                "collector_type1": "ipfix-udp",
                "collector_type2": "ipfix-udp",
                "if_wan_tx": True,
                "enable": True,
                "ipaddr1": (lab_credentials.get('ip_2151')),
                "if_lan_rx": True,
                "ipaddr2": ("0.0.0.0"),
                "if_lan_tx": True,
                "if_wan_rx": True,
                "ipfix_tmplt_rfrsh_t": 1,
                "port1": 2055,
                "port2": 2055,
               "optional_ies": {"app_perf_ies": False, "zbf_ies": True}
            }
        self.tcpTrafficType = "SSH"


    def test_TCP_flow_export_AD_RT_SND_with_FWZ_Enabled(self):

        self.sendTrafficAndGetRestFlows(traffic_type='tcp_tunnel')

        flowdetails = self.flowdetails


        RestFlowDict = [{'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol']=='tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' (')[0],
                     'cflow.tos': '0x00000048',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Outbound LAN pkts'],
                     'cflow.octets' : flowdetails['General']['Stats']['Outbound LAN bytes'],
                     'cflow.outputint': '0',
                     'cflow.inputint': self.interface[flowdetails['General']['Route']['Ingress interface']]
                     },
                    {
                    'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                    'cflow.appl_name':(flowdetails['AVC/DNS']['Application']['Application']).split(' (')[0],
                    'cflow.tos': '0x00000000',
                    'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                    'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                    'cflow.packets': flowdetails['General']['Stats']['Outbound WAN pkts'],
                    'cflow.octets':  flowdetails['General']['Stats']['Outbound WAN bytes'],
                    'cflow.inputint': '0',
                    'cflow.outputint':self.interface['sp_wan']
                    },

                    {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' (')[0],
                     'cflow.tos': '0x00000048',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound WAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound WAN bytes'],
                     'cflow.inputint': self.interface['sp_wan'],
                     'cflow.outputint': '0'
                    },
                    {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' (')[0],
                     'cflow.tos': '0x00000048',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound LAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound LAN bytes'],
                     'cflow.inputint': '0',
                     'cflow.outputint': self.interface[flowdetails['General']['Route']['Ingress interface']]
                    }

                    ]


        flows, value = self.verify_flow_export(expectedFlowDict=RestFlowDict,traffic_type='tcp_tunnel',temp_id ='id=257')




