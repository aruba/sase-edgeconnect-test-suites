import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_ipheader_compression,
    pytest.mark.test_tc05_TE_1171_VXOA_70008_ipheader_compression_globalflag_disabled_boost_disabled_optpolicy_disabled
]
class TestTC05TE1171VXOA70008IPHeaderCompression(SystemVxoaIPHeaderCompressionTemp, TestCase):
    """
    vxoa-72247 : Testcase to verify IP Header Compression is set to No in flows,
     if global flag is disabled, boost is diabled and ip header compression is disabled in Optimization Policy
    test steps:
    1.Configure and apply BIO
    2.Verify the tunnels are up
    3.If using route policy instead of BIO, Use Application as match criteria to add route policy
    4.Set the route policy destination on local appliance and remote appliance
    5.Configure IP Header Compression in Optimization Policy
    5.Send openssl command to the internet
    6.Check the flow details
    author: rbaranwal
    Category: Optimization Policy
    Feature:IP Header Compression
    CFD: TE-1171 VXOA-70008
    Supported version: 9.4.1
    """

    def test_tc05_TE_1171_VXOA_70008_ipheader_compression_globalflag_disabled_boost_disabled_optpolicy_disabled(self):
        self.global_header_compression_flag = "false"
        self.boostEnable = False
        self.opt_policy_header_compression = "No"
        self.exp_header_compression_val_in_flow = "No"
        self.systemIPHeaderCompressionTemp()

