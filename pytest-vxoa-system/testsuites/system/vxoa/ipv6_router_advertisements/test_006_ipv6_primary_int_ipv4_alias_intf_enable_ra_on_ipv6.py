import pytest
import time
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from conftest import assert_equal


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_006_ipv6_primary_int_ipv4_alias_intf_enable_ra_on_ipv6
]
class Test006Ipv6PrimaryIntfIpv4AliasIntfEnableRaOnIpv6(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78626: Enable RA for IPv6 primary inteface and IPv4 alias interface.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. On deployment page add IPv6 primary interface and IPv4 alias interface.
        2. Configure RA on IPv6 primary interface.
        3. Verify it throws an exception "DHCP server/relay/RA is not supported if alias interface is configured".
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]
        self.ipv4_addr = '.'.join(self.spb_lan0_ip.split('.')[:3]) + '.30'

    def test_006_ipv6_primary_int_ipv4_alias_intf_enable_ra_on_ipv6(self):
        self.add_sub_interface(self.spb, self.ra_intf1, self.ipv4_addr, mask='24', wanNexthop="0.0.0.0")

        result= self.config_ra(self.spb, self.ra_intf1, self.ipv6_addr[0].split('/')[0],
                               managed_flag=self.ra_conf['managedflag'], other_flag=self.ra_conf['otherconfigflag'],
                               link_mtu=self.ra_conf['linkmtu'], max_interval=self.ra_conf['maxinterval'],
                               min_interval=self.ra_conf['mininterval'], hop_limit=self.ra_conf['hoplimit'],
                               rtr_pref=self.ra_conf['routerpreference'],
                               rtr_def_lifetime=self.ra_conf['routerdeflifetime'],
                               reachable_time=self.ra_conf['reachabletime'], retrans_timer=self.ra_conf['retranstimer'],
                               prefix_options=self.ra_conf['prefix_id'])
        exp_err_msg = self.drive_data['ra_not_support_on_alias_err'][0]
        assert_equal(result, exp_err_msg,"Expected err msg is: %s, but actual err msg is: %s" % (exp_err_msg, result))

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



