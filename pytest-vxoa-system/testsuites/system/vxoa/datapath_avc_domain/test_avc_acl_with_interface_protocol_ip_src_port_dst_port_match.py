import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_acl_with_interface_protocol_ip_src_port_dst_port_match
]
class TestAVCAclWithInterfaceProtocolIpSrcPortDstPortMatch(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4154:ACL use(CLI command):Interface, Protocol, DSCP, IP/Subnet,Port and Application,verify on the Web UI
    # Enter the CLI command: "access-list EkAcl1 30 permit matchstr protocol:tcp,vlan:lan0,src_ip:<redacted-ip>/32,src_port:0,dst_port:443,either_dns:*python*", verify on the Web UI
    author: xkong
    """
    def configACLPolicy(self):
        sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")
        self.step.genInfo('Get spa version: %s' % sp_version)

        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add a ACL policy rule on appliance %s, set Domain with %s" % (app, self.domain))
                if sp_version > 815 or sp_version == 0:
                    sess.execute('access-list %s 10 permit matchstr protocol:tcp,vlan:lan0,src_ip:%s/24,dst_port:%s,either_dns:%s' % (self.acl_name, self.tgb_src_ip, self.port, self.domain))
                else:
                    sess.execute(('access-list %s 10 permit matchstr protocol:tcp,vlan:lan0,src_ip:%s/24,dst_ip:0.0.0.0/0,src_port:0,dst_port:%s,either_dns:%s') % (self.acl_name,self.tgb_src_ip,self.port,self.domain))
            else:
                self.step.genStep("Add a ACL policy rule on appliance %s, set Domain with %s" % (app, self.domain))
                sess.execute(('access-list %s 10 permit matchstr protocol:tcp,vlan:lan0,src_ip:0.0.0.0/0,dst_ip:%s/24,src_port:%s,either_dns:%s')% (self.acl_name,self.tgb_src_ip,self.port,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def test_AVCAclWithInterfaceProtocolIpSrcPortDstPortMatch(self):
        self.systemVxoaAvcDomainTemp()