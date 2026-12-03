import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_acl_with_app_interface_protocol_dscp_ip_port_match
]
class TestAVCGeoLocationAclWithAppInterfaceProtocolDscpIpPortMatch(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4392:ACL fields:Application, Interface, Protocol, DSCP, IP/Subnet, Port
    #Enter a dest GEO Location name in the ACL policy, use the ACL in a route policy, verify, ACL fields: Application, Interface, Protocol, DSCP, IP/Subnet,Port, check CLI, logs for errors
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name, app, self.geo_location))
                sess.execute('access-list %s 10 permit matchstr application:%s,dscp:be,protocol:ip,vlan:lan0,src_ip:%s/24,dst_ip:0.0.0.0/0,dst_geo:"%s"' % (self.acl_name,self.app_definition_name,self.tgb_src_ip,self.geo_location))
            else:
                self.step.genStep("Add a ACL policy rule on appliance %s, set Domain with %s" % (app, self.domain))
                sess.execute('access-list %s 10 permit matchstr application:%s,dscp:be,protocol:ip,vlan:lan0,src_ip:0.0.0.0/0,dst_ip:%s/24,dst_geo:"%s"' % (self.acl_name,self.app_definition_name,self.tgb_src_ip,self.geo_location))
        time.sleep(3)

    def test_AVCGeoLocationAclWithAppInterfaceProtocolDscpIpPortMatch(self):
        self.systemVxoaAvcDomainTemp()
