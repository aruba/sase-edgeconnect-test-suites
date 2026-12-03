import pytest
import random
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_009_enable_ra_config_with_more_than_10_prefixes
]
class Test009EnableRaConfigWithMoreThan10Prefixes(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78629: Configure RA on IPv6 Interface with more than 10 prefixes.

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Add 11 prefixes to the RA configuration.
        3. Verify it throws an exception "lan0: Router Advertisement, Invalid value,
        maximum 10 prefix options can be configured".
    """

    def init(self):
        self.prefix_valid_lifetime_range = self.drive_data['prefix_valid_lifetime_range'][0].split('-')
        self.prefix_prfrd_lifetime_range = self.drive_data['prefix_prfrd_lifetime_range'][0].split('-')
        self.spb = self.sps[0]
        for i in range(2, 12):
            prefix_prfrd_lifetime = random.randint(
                int(self.prefix_prfrd_lifetime_range[0]),
                int(self.prefix_prfrd_lifetime_range[1])
            )

            #prefix valid lifetime must be greater than preferred lifetime
            prefix_valid_lifetime = random.randint(
                prefix_prfrd_lifetime + 1,
                int(self.prefix_valid_lifetime_range[1])
            )
            self.ra_conf['prefix_id'][str(i)] =  {"self": i,
                                                  "autonomous": random.choice([True, False]),
                                                  "onlink": random.choice([True, False]),
                                                  "prefix": "%s::/64" % (3000 + i*500),
                                                  "prefixvalidlifetime": prefix_valid_lifetime,
                                                  "prfrdlifetime": prefix_prfrd_lifetime}

    def test_009_enable_ra_config_with_more_than_10_prefixes(self):
        result = self.config_ra(self.spb, self.ra_intf1, managed_flag=self.ra_conf['managedflag'],
                                other_flag=self.ra_conf['otherconfigflag'],link_mtu=self.ra_conf['linkmtu'],
                                max_interval=self.ra_conf['maxinterval'], min_interval=self.ra_conf['mininterval'],
                                hop_limit=self.ra_conf['hoplimit'], rtr_pref=self.ra_conf['routerpreference'],
                                rtr_def_lifetime=self.ra_conf['routerdeflifetime'],
                                reachable_time=self.ra_conf['reachabletime'],
                                retrans_timer=self.ra_conf['retranstimer'],
                                prefix_options=self.ra_conf['prefix_id'])
        exp_err_msg = self.drive_data['max_prefix_err'][0] % self.ra_intf1
        assert_equal(result, exp_err_msg, "Expected err msg is: %s, but actual err msg is: %s" % (exp_err_msg, result))

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



