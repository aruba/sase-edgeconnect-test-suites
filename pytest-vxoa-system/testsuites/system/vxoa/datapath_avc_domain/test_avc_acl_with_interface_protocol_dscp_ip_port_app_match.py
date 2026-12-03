import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_acl_with_interface_protocol_dscp_ip_port_app_match
]
class TestAVCAclWithInterfaceProtocolDscpIpPortAppMatch(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4151:ACL,use:Interface, Protocol, DSCP, IP/Subnet,Port and Application,verify match
    # Pos: Enter a domain name in the ACL policy, use the ACL in a route policy,use: Interface, Protocol, DSCP, IP/Subnet,Port and Application, verify match, check CLI, logs for errors
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add a ACL policy rule on appliance %s, set Domain with %s" % (app, self.domain))
                sess.execute('access-list %s 10 permit matchstr application:%s,dscp:be,protocol:ip,vlan:lan0,src_ip:%s/24,dst_ip:0.0.0.0/0,either_dns:%s' % (self.acl_name,self.app_definition_name,self.tgb_src_ip,self.domain))
            else:
                self.step.genStep("Add a ACL policy rule on appliance %s, set Domain with %s" % (app, self.domain))
                sess.execute('access-list %s 10 permit matchstr application:%s,dscp:be,protocol:ip,vlan:lan0,src_ip:0.0.0.0/0,dst_ip:%s/24,either_dns:%s' % (self.acl_name,self.app_definition_name,self.tgb_src_ip,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def test_AVCAclWithInterfaceProtocolDscpIpPortAppMatch(self):
        self.systemVxoaAvcDomainTemp()
