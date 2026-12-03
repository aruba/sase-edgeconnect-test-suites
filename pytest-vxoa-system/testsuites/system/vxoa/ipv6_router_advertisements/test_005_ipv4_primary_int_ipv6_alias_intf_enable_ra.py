import pytest
import time
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from conftest import assert_equal


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_005_ipv4_primary_int_ipv6_alias_intf_enable_ra
]
class Test005Ipv4PrimaryIntfIpv6AliasIntfEnableRa(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78625: IPv6 alias interface and IPv4 primary interface without enabling RA.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. On deployment page add IPv4 primary interface and IPv6 alias interface.
        2. Verify that RA process not started and radvd configuration file is empty.
        3. Configure RA on IPv6 alias interface.
        4. Verify it throws an exception "DHCP server/relay/RA is not supported if alias interface is configured".
    """

    def init(self):
        self.spb = self.sps[0]
        self.spb_sess = self.spsession[self.spb['name']]

    def test_005_ipv4_primary_int_ipv6_alias_intf_enable_ra(self):
        dep_data = copy.deepcopy(self.spb_init_org_deployment)
        for mode_if in dep_data.get("modeIfs", []):
            if mode_if.get("ifName") == self.ra_intf1:
                for appliance_ip in mode_if.get("applianceIPs", []):
                    appliance_ip["ip"] = self.spb_lan0_ip
                    appliance_ip["mask"] = '24'
                    appliance_ip["wanNexthop"] = '0.0.0.0'
                    break
        self.step.genInfo("Deployment data is: %s" % dep_data)
        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, self.spb)
        self.add_sub_interface(self.spb, self.ra_intf1, self.ipv6_addr_sub_intf[0].split('/')[0], mask='64',
                               wanNexthop="::")
        assert_false(self.is_radvd_service_running(self.spsession[self.spb['name']]),
                    'radvd service is running on %s even if RA is not enabled.' % self.spb['name'])

        assert_true(self.is_radvd_conf_file_empty(self.spsession[self.spb['name']]),
                     'radvd conft file is not empty on %s even if RA is not enabled.' % self.spb['name'])
        result= self.config_ra(self.spb, self.ra_intf1, self.ipv6_addr_sub_intf[0].split('/')[0],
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



