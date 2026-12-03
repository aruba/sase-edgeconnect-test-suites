import lab_credentials
import pytest
from tabnanny import verbose

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6_ra,
    pytest.mark.test_007_enable_ra_config_with_more_than_one_prefix
]
class Test007EnableRaConfigWithMoreThanOnePrefix(SystemVxoaIPv6RaTemp, TestCase):
    """
    VXOA-78627: Enable the RA configuration More than one prefix (2 prefixes).

    Supported Version: 9.5.2.x
    Category/group: ROUTING
    Feature: IPv6 Router Advertisements (RA)
    author: npadala

    steps:
        1. Enable RA on the IPv6 configured lan interface (lan0).
        2. Add more than one prefix to the RA configuration. (2 prefixes)
        3. Verify the radvd Configuration file has all the prefixes added.
        4. Verify that RA process started and Appliance sending RA Message to Host.
        5. Verify all the prefixes are advertised in the RA message.
    """

    def init(self):
        self.spb = self.sps[0]
        self.ra_conf['prefix_id']['2'] =  {"self": 2,
                                           "autonomous": True,
                                           "onlink": False,
                                           "prefix": (lab_credentials.get('ip6_0729') + "/64"),
                                           "prefixvalidlifetime": 4294967290,
                                           "prfrdlifetime": 4294967290}

    def test_007_enable_ra_config_with_more_than_one_prefix(self):
        self.SystemVxoaIPv6RaTemp()

    def cleanup(self):
        try:
            self.restore_deployment_using_rest(self.spb, self.spb_init_org_deployment)
            time.sleep(30)
            self.remove_tg_ip_based_on_ra_prefix(self.tgs[0], self.exp_prefixes)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



