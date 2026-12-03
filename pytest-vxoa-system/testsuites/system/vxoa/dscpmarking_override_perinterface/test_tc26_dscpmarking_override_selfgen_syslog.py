import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_dscp_marking,
    pytest.mark.test_tc26_dscpmarking_override_selfgen_syslog
]
class TestDSCPMarkingSelfGenSyslog(SystemDSCPPerfInterfaceTemp, TestCase):
    """
    VXOA-60010: Testcase to Verify per interface DSCP marking for self gen traffic (syslog).
    author: rbaranwal
    """

    def init(self):
        self.existing_dscp = 'any'
        self.new_dscp = 'cs6'

    def test_tc26_dscpmarking_override_selfgen_syslog(self):
        BIOdetail = {
            'name': "Catchall",
            'wanPorts': {
                "primary": ['1'],
                "backup": ['7']
            },
            'boostTraffic': True,
            'wanDscp': 'trust-lan',
            'zoneId': 0,
            'overlayFallbackOption': '1',
            'internetPolicy': {
                'policyList': ['backhaul_via_overlay', 'local_breakout'],
                'localBreakout': {'primary': ['2'], "backup": []}},
            'match': {
                'overlayAcl': "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
            }
        }
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO="Catchall", sps=[self.sp1, self.sp2])
        self.verifyTunnelsUpCount(self.allspsessions, max_tun=2, loops=60, passthroughinclude=False)


        self.AddDSCPOverride(self.wan_int, self.existing_dscp, self.new_dscp, sp=self.sp1)
        self.updateMGMTServices(sp=self.sp1, syslogd=self.wan_int)
        #tcpdumpfile = self.startPacketCapture(self.sp1, capture_int=self.wan_int, src_ip=self.src_ip, dst_ip=self.tg_server['datapath_ip'], capture_min_datasize=900)
        self.configureSyslog(self.sp1, self.tg_server['datapath_ip'])
        time.sleep(30)
        #self.stopPacketCapture(self.sp1)
        # self.scp_file_from_appliance_to_tg(self.sp1, tcpdumpfile, self.tg_client, self.tdumpfile)
        # jsondata = self.convert_pcap_to_json_on_tg(self.tg_client, self.tdumpfile)
        # capdata = json.loads(jsondata)
        # exp_dscp_val = self.dscp_map[self.new_dscp]['decimal']
        # self.verifyCaptureDSCPvalues(capdata, exp_dscp_val)

        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'Per Interface DSCP',
             'value': 'Yes'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'Egress DSCP Values',
             'value': 'Multiple'
             },


        ]
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=514,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'QoS',
            'flow_field': 'WAN RX DSCP',
            'value': self.new_dscp + " (ecn:0)"
        }]
        assert_true(self.verifyFlowDetail(src_ip=self.src_ip, dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp2, port=514, multiple_details=True,
                                          expected_flow_details=expected_flow_details))


    def tearDown(self):
        self.removeSyslog(self.sp1, self.tg_server['datapath_ip'])
        self.updateMGMTServices(sp=self.sp1, syslogd='any')
        self.deleteDSCPOverride()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
