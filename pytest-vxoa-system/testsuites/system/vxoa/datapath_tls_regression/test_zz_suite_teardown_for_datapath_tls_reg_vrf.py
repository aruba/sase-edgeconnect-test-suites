import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.datapath_tls_regression_proxy_vrf,
    pytest.mark.datapath_tls_regression_proxy_vrf_mini,
    pytest.mark.test_zz_suite_teardown_for_ssl_vrf
]
class Test_zz_suite_teardown_for_ssl_vrf(SystemVxoaVRFTemp, TestCase):
    """
    VXOA-:
    Set default segment on Appliances
    disable vrf
    author: Daneswari
    """
    def setUp(self):
        self.vrf_init()

    def test_zz_suite_teardown_for_ssl_vrf(self):
        #configire Deployment  page of 3 appliances.
        self.delete_segments()
        self.disable_vrf()