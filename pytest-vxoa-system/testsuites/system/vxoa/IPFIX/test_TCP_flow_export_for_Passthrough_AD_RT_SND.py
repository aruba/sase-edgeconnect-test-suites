import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.appliancerestsession import *


pytestmark = [
    pytest.mark.IPFIX,
    pytest.mark.TCP,
    pytest.mark.test_TCP_flow_export_for_Passthrough_AD_RT_SND
]

class TestTCPflowexportforPassthroughADRTSND(FlowExport,TestCase):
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
               "optional_ies": {"app_perf_ies": True, "zbf_ies": False},
            }
        self.tcpTrafficType = "SSH"

    def test_TCP_flow_export_for_Passthrough_AD_RT_SND(self):

        self.sendTrafficAndGetRestFlows(traffic_type='tcp_passthrough')

        flowdetails = self.flowdetails
        RT = flowdetails ['App Perf']['Application Performance']['Server Response Time (RT)']
        AD = flowdetails['App Perf']['Application Performance']['Application Delay(AD)']
        SND = flowdetails['App Perf']['Application Performance']['Network To Server Delay (SND)']
        CND = flowdetails['App Perf']['Application Performance']['Network To Client Delay (CND)']
        SRT = flowdetails['App Perf']['Application Performance']['Client To Server Response Delay (Total Delay)']


        AD = float(AD.split('ms')[0])
        CND = float(CND.split('ms')[0])
        SND = float(SND.split('ms')[0])
        RT = float(RT.split('ms')[0])
        AD_Cal = RT - SND
        allowed_error = 0.05
        assert_true(abs(AD - AD_Cal) <= allowed_error)
        assert_true(SND != CND)
        assert_true(SRT,CND + SND)


        RestFlowDict = [{'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                     'cflow.tos': '0x00000048',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Outbound LAN pkts'],
                     'cflow.octets' : flowdetails['General']['Stats']['Outbound LAN bytes'],
                     'cflow.outputint': '0',
                     'cflow.inputint': self.interface[flowdetails['General']['Route']['Ingress interface']],
                     'cflow.flow_id':flowdetails['General']['Stats']['Flow ID']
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
                    'cflow.outputint':self.interface['wan0'],
                    'cflow.flow_id': flowdetails['General']['Stats']['Flow ID']
                    },

                    {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                     'cflow.tos': '0x00000048',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound WAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound WAN bytes'],
                     'cflow.inputint': self.interface['wan0'],
                     'cflow.outputint': '0',
                     'cflow.flow_id':flowdetails['General']['Stats']['Flow ID']
                    },
                    {'cflow.protocol': ('6' if flowdetails['AVC/DNS']['Application']['Protocol'] == 'tcp' else 'tcp'),
                     'cflow.appl_name': (flowdetails['AVC/DNS']['Application']['Application']).split(' ')[0],
                     'cflow.tos': '0x00000048',
                     'cflow.srcaddr': flowdetails['General']['Stats']['Dest IP'],
                     'cflow.dstaddr': flowdetails['General']['Stats']['Source IP'],
                     'cflow.packets': flowdetails['General']['Stats']['Inbound LAN pkts'],
                     'cflow.octets': flowdetails['General']['Stats']['Inbound LAN bytes'],
                     'cflow.inputint': '0',
                     'cflow.outputint': self.interface[flowdetails['General']['Route']['Ingress interface']],
                     'cflow.flow_id':flowdetails['General']['Stats']['Flow ID']
                    }

                    ]

        flows, value = self.verify_flow_export(RestFlowDict,traffic_type='tcp_passthrough',temp_id='id=258')

        RestFlowDict = [{'Enterprise Private entry: (Ecorg Systems, Inc.) Type 11: Value' : round(RT,2),
                     'Enterprise Private entry: (Ecorg Systems, Inc.) Type 12: Value' : round(SND,2),
                     'Enterprise Private entry: (Ecorg Systems, Inc.) Type 13: Value': round(CND,2),
                     'Enterprise Private entry: (Ecorg Systems, Inc.) Type 16: Value': round(AD, 2),
                     'Enterprise Private entry: (Ecorg Systems, Inc.) Type 15: Value':  round(CND + SND,2)
                         }
                    ]

        self.verify_TCP_app_delay_stats(RestFlowDict[0], value)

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



