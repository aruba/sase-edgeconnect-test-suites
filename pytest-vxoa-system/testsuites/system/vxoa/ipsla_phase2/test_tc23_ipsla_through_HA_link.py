import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import time
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla_phase2,
    pytest.mark.test_tc23_ipsla_through_HA_link
]
class TestIpslaThroughHALink(SystemVxoaTemp, TestCase):
    """
    VXOA-57967: Validate IPSLA functionality for HA link (VXOA-57400).
    author: srath
    """

    def test_tc23_ipsla_through_HA_link(self):
        try:
            BIOdetail = {'name': "Catchall",
                         'wanPorts': {"primary": ['1', '7'], "backup": []},
                         'boostTraffic': True,
                         'zoneId': 0,
                         'overlayFallbackOption': '1',
                         'internetPolicy': {"policyList": ["local_breakout","backhaul_via_overlay"],
                                            "localBreakout": {"primary": ["2"], "backup": []}},
                         'match': {
                             "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
            self.base_init()
            self.HA_appliances = self.drive_data['HA_appliances']
            self.HA_interfaces = self.drive_data['HA_interfaces']
            self.update_deployment_profile(sp=self.sps[1], all_update=False,label_update=True, interfaces=["wan0"], labels=["MPLS2"])
            self.update_deployment_profile(sp=self.sps[3], all_update=False,label_update=True, interfaces=["wan0"], labels=["MPLS2"])
            self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1], haint1=self.HA_interfaces[0],
                               haint2=self.HA_interfaces[1], hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=100)
            self.createBIO(BIOdetail=BIOdetail)
            self.applyBIO(BIO="Catchall", sps=self.sps)
            sp = self.sps[1]
            output = self.spsession[sp['name']].execute("show ip-tracking ipsla-if-debug")
            ha_int = re.findall(r'Interface.*:.*',output)
            self.step.genInfo(str(ha_int))
            num_of_ips = re.findall(r'# of IPs .*:.*(\d+)', output)
            assert self.HA_interfaces[1] in ha_int[0] and int(num_of_ips[0]) > 0, "IPSLA packets not present on HA interface"
        finally:
            self.removeBIO()
            self.deleteHAgroup()
