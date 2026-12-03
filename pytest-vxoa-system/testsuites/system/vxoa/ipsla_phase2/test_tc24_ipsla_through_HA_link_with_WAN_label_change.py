import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_phase2,
    pytest.mark.test_tc24_ipsla_through_HA_link_with_WAN_label_change
]
class TestIpslaThroughHALinkWithWANLabelChange(SystemVxoaTemp, TestCase):
    """
    VXOA-57968: Validate IP SLA Breaks in Edge HA with WAN Label Changes used for internet breakout(VXOA-48384, VXOA-30662)
    author: srath
    """

    def test_tc24_ipsla_through_HA_link_with_WAN_label_change(self):
        try:
            BIOdetail = {'name': "Catchall",
                         'wanPorts': {"primary": ['1', '7'], "backup": []},
                         'boostTraffic': True,
                         'zoneId': 0,
                         'overlayFallbackOption': '1',
                         'internetPolicy': {"policyList": ["local_breakout","backhaul_via_overlay"],
                                            "localBreakout": {"primary": ["2","6"], "backup": []}},
                         'match': {
                             "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
            self.base_init()
            self.HA_appliances = self.drive_data['HA_appliances']
            self.HA_interfaces = self.drive_data['HA_interfaces']
            self.update_deployment_profile(sp=self.sps[1], all_update=False,label_update=True, interfaces=["wan0"], labels=["MPLS2"])
            self.update_deployment_profile(sp=self.sps[3], all_update=False,label_update=True, interfaces=["wan0"], labels=["MPLS2"])
            self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], haint1=self.HA_interfaces[0], haint2=self.HA_interfaces[1], hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=100, app1_lan_ha_ips=[], app1_wan_ha_ips=[], app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[])
            self.createBIO(BIOdetail=BIOdetail)
            self.applyBIO(BIO="Catchall", sps=self.sps)
            self.update_deployment_profile(sp=self.sps[1], all_update=False,label_update=True, interfaces=["wan1"], labels=["INET2"])
            time.sleep(60) # Waiting for IPSLA state to reach it's final state
            sp = self.sps[1]
            output = self.spsession[sp['name']].execute("show ip-tracking ipsla-ip-debug")
            all_ipsla_states = re.findall(r'Final State.*:.*',output)
            for state in all_ipsla_states:
                assert "UP" in state , "IPSLA status for HA showing Down after changing label from INET 1 to INET2"
            self.check_tunnel_status(sp=self.sps[0], tunnel='all', tunnel_type='passThrough', expected_admin_status='up', expected_oper_status='Up - Active')
            self.check_tunnel_status(sp=self.sps[1], tunnel='all', tunnel_type='passThrough', expected_admin_status='up', expected_oper_status='Up - Active')
            self.update_deployment_profile(sp=self.sps[1], all_update=False,label_update=True, interfaces=["wan1"], labels=["INET1"])
            time.sleep(60)  # Waiting for IPSLA state to reach it's final state
            output = self.spsession[sp['name']].execute("show ip-tracking ipsla-ip-debug")
            all_ipsla_states = re.findall(r'Final State.*:.*', output)
            for state in all_ipsla_states:
                assert "UP" in state, "IPSLA status for HA showing Down after changing back label from INET 2 to INET1"
            self.check_tunnel_status(sp=self.sps[0], tunnel='all', tunnel_type='passThrough',
                                     expected_admin_status='up', expected_oper_status='Up - Active')
            self.check_tunnel_status(sp=self.sps[1], tunnel='all', tunnel_type='passThrough',
                                     expected_admin_status='up', expected_oper_status='Up - Active')
        finally:
            self.removeBIO()
            self.deleteHAgroup()
