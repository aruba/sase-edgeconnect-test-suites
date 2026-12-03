import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.TCP,
    pytest.mark.test_TCP_flow_export_for_Passthrough
]

class TestTCPflowexportforPassthrough(FlowExport,TestCase):
    """
    VXOA-: 
    author: Natasha


    verify following fields for TCP passthrough Traffic with peer unavilable action as
    best route:
    protocol type,IP class of service,application name, destination IP
    source IP,packet count,template id, ingress and egress interface

    """
    def init(self):
        self.step.genInfo("create overlay with peer unavilable action as best route")
        ol_fallback_bestroute = {'name': "bestroutefb",
                                 'wanPorts': {"primary": ['1'], "backup": []},
                                 'boostTraffic': True,
                                 'zoneId': 0,
                                 'overlayFallbackOption': '1',
                                 'internetPolicy': {"policyList": ["local_breakout", "backhaul_via_overlay"],
                                                    "localBreakout": {"primary": ["2"], "backup": []}},
                                 'match': {
                                     "overlayAcl": "{\"data\":{\"Overlay_bestroutefb\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        id = self.gms_rest.addOverlay(ol_fallback_bestroute)
        self.gms_rest.addApplyOverlays(overlayid=id)

    def test_TCP_flow_export_for_Passthrough(self):
        self.sendTrafficAndGetRestFlows(traffic_type='tcp_passthrough')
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

        self.verify_flow_export(RestFlowDict,traffic_type='tcp_passthrough',temp_id='id=256')

    def tearDown(self):
        self.step.genStep('Restore all settings.')
        self.remove_netFlow_SP1()
        clearAllTgInfos(self.tgs)
        self.spsession.close()
        self.spbsession.close()
        self.spsession_shell.close()
        ol = {"name":"Testol",
            "topology":{"topologyType":1,"hubs":[],"useRegions":False,"externalHubs":[]},
            "match":{"overlayAcl":"{\"data\":{\"Overlay_Testol\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
            "wanPorts":{"primary":["1"],"backup":[],"multiCrossConnect":{},"secondary":[]},
            "bondingPolicy":2,
            "internetPolicy":{"policyList":["local_breakout"],"localBreakout":{"primary":["2"],"backup":[]},"pathLoad":1,"serviceLevelObjective":1,"brownoutLossThreshold":0,"brownoutLatencyThreshold":0,"brownoutJitterThreshold":0,"bandwidthThreshold":80,"excludeBrownoutLinks":False}}
        self.gms_rest.removeApplyOverlay()
        self.gms_rest.delOverlays()
        id = self.gms_rest.addOverlay(ol)
        self.gms_rest.addApplyOverlays(overlayid=id)



