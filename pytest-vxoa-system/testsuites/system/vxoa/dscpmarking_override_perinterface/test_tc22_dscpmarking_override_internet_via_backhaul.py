import lab_credentials
import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc22_dscpmarking_override_internet_via_backhaul
]
class TestDSCPMarkingInternetBackhaul(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60006: Verify per interface DSCP marking with Internet via backhaul
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'af11'
        self.new_dscp = 'cs6'
        self.existing_dscp_inet = 'af11'
        self.new_dscp_inet = 'cs2'
        self.wan_int_inet = 'wan3'

    def test_tc22_dscpmarking_override_internet_via_backhaul(self):
        self.addSubnet()
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ['1'], "backup": ['7']},
                     'boostTraffic': True,
                     "wanDscp": 'trust-lan',
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": ["2"], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO="Catchall", sps=[self.sp1, self.sp2])
        self.verifyTunnelsUpCount(self.allspsessions, max_tun=2, loops=60, passthroughinclude=False)
        self.AddDSCPOverride(self.wan_int, self.existing_dscp, self.new_dscp, sp=self.sp1)
        self.AddDSCPOverride(self.wan_int_inet, self.existing_dscp_inet, self.new_dscp_inet, sp=self.sp2)
        tcpdumpfile1 = self.startPacketCapture(self.sp1, capture_int=self.wan_int, src_ip=self.src_ip, capture_min_datasize=900)
        tcpdumpfile2 = self.startPacketCapture(self.sp2, capture_int=self.wan_int_inet, src_ip=(lab_credentials.get('ip_2211')),
                                              capture_min_datasize=900)
        self.tg_client['tgsess'].execute(('nohup hping3 -1 ' + lab_credentials.get('ip_0385') + ' -o 28 -d 916 > nohup_hping3.out &'))
        time.sleep(30)
        self.stopPacketCapture(self.sp1)
        self.stopPacketCapture(self.sp2)

        self.scp_file_from_appliance_to_tg(self.sp1, tcpdumpfile1, self.tg_client, self.tdumpfile)
        capdata = self.convert_pcap_to_json_on_tg(self.tg_client, self.tdumpfile)
        #capdata = json.loads(jsondata)
        exp_dscp_val = self.dscp_map[self.new_dscp]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)

        self.scp_file_from_appliance_to_tg(self.sp2, tcpdumpfile2, self.tg_client, self.tdumpfile)
        capdata = self.convert_pcap_to_json_on_tg(self.tg_client, self.tdumpfile)
        #capdata = json.loads(jsondata)
        exp_dscp_val = self.dscp_map[self.new_dscp_inet]['decimal']
        self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'Per Interface DSCP',
             'value': 'Yes'
             }
            ,
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.ol_tunnel
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=(lab_credentials.get('ip_0385')), sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.stophping3(self.tg_client)
        self.delSubnets()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
