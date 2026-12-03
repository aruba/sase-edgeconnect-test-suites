import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_ipheader_compression,
    pytest.mark.test_tc08_TE_1171_VXOA_70008_ipheader_compression_globalflag_enabled_boost_disabled_optpolicy_enabled
]
class TestTC08TE1171VXOA70008IPHeaderCompression(SystemVxoaIPHeaderCompressionTemp, TestCase):
    """
        vxoa-72250 : Testcase to verify IP Header Compression is set to Yes in flows,
         if global flag is enabled, boost is disabled and ip header compression is enabled in Optimization Policy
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

    def test_tc08_TE_1171_VXOA_70008_ipheader_compression_globalflag_enabled_boost_disabled_optpolicy_enabled(self):
        self.global_header_compression_flag = "true"
        self.boostEnable = False
        self.opt_policy_header_compression = "Yes"
        self.exp_header_compression_val_in_flow = "Yes"
        self.systemIPHeaderCompressionTemp()

