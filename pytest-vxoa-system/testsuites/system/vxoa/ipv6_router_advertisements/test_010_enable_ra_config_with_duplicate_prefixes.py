import pytest
import random
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_010_enable_ra_config_with_duplicate_prefixes
]
class Test010EnableRaConfigWithDuplicatePrefixes(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78630: Configure RA with duplicate prefix on the interface.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Add duplicate prefixes to the RA configuration.
        3. Verify it throws an exception "lan0: Router Advertisement,  Invalid value,
        duplicate prefixes are not allowed for the same interface".
    """

    def init(self):
        self.spb = self.sps[0]
        self.ra_conf['prefix_id']['2'] = self.ra_conf['prefix_id']['1'].copy()
        self.ra_conf['prefix_id']['2']['self'] = 2

    def test_010_enable_ra_config_with_duplicate_prefixes(self):
        result = self.config_ra(self.spb, self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                                other_flag=self.ra_conf['otherconfigflag'],link_mtu=self.ra_conf['linkmtu'],
                                max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                                hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                                rtr_def_lifetime=self.ra_conf['routerdeflifetime'],
                                reachable_time=self.ra_conf['reachabletime'],
                                retrans_timer=self.ra_conf['retranstimer'],
                                prefix_options=self.ra_conf['prefix_id'])
        exp_err_msg = self.drive_data['dup_prefix_err'][0] % self.ra_intf1
        assert_equal(result, exp_err_msg, "Expected err msg is: %s, but actual err msg is: %s" % (exp_err_msg, result))

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



