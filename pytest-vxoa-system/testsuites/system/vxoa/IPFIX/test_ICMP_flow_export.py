import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.test_ICMP_flow_export
]

class Testflowexport(FlowExport,TestCase):
    """
    VXOA-: 
    author: Natasha


    verify follwing fields for ICMP Traffic:
    protocol type,IP class of service,application name, destination IP
    source IP,packet count, ingress and egress interface


    """
    def init(self):
        pass


    def test_ICMP_flow_export(self):
        self.sendTrafficAndGetRestFlows()
        '''
        flo src  dst  pckno	InI	opI	proto	octate	TOS	app_name	seq	
        1	tga	 tgb	1	 0	 7	  1	    176	    0	icmp	    2(Wan Tx)
        2	tgb	 tga	1	 7	 0	  1	    176	    0	icmp	    3(Wan Rx)
        3	tgb	 tga	1	 0	 5	  1	    84	    0	icmp	    4(Lan Tx)
        4	tga	 tgb	1	 5	 0	  1	    84	    0	icmp	    1(Lan rx)

        '''
        #Expected flows
        flowdetails = self.flowdetails
        RestFlowDict = [{'cflow.protocol': ('1' if flowdetails['AVC/DNS']['Application']['Protocol']=='icmp' else 'icmp'),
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
                    'cflow.protocol': ('1' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'icmp' else 'icmp'),
                    'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                    'cflow.tos': '0x00000000',
                    'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                    'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                    'cflow.packets': flowdetails['General']['Stats']['Outbound WAN pkts'],
                    'cflow.octets':  flowdetails['General']['Stats']['Outbound WAN bytes'],
                    'cflow.inputint': '0',
                    'cflow.outputint':self.interface['sp_wan']
                    },

                    {'cflow.protocol': ('1' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'icmp' else 'icmp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                     'cflow.tos': '0x00000000',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound WAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound WAN bytes'],
                     'cflow.inputint': self.interface['sp_wan'],
                     'cflow.outputint': '0'
                    },
                    {'cflow.protocol': ('1' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'icmp' else 'icmp'),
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

        self.verify_flow_export(RestFlowDict)


