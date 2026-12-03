import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_acl_with_app_interface_protocol_dscp_ip_port
]
class TestAVCSaasAclWithAppInterfaceProtocolDscpIpPort(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4541:ACL,use:Aplication, Interface, Protocol, DSCP, IP/Subnet,Port,verify match
    # Enter a dest SaaS application name in the ACL policy, use the ACL in a route policy, verify, ACL fields: Application, Interface, Protocol, DSCP, IP/Subnet,Port, check CLI, logs for errors
    author: xkong
    """
    def configACLPolicy(self):
        self.beyond816 = compareApplianceVersion(self.spsessions[0], "8.1.6")
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add a ACL policy rule on appliance %s" % app)
                sess.execute(('access-list %s 10 permit matchstr dst_service:%s,either_ip:' + lab_credentials.get('ip_2165') + '/32,dscp:be,protocol:ip,application:%s') % (self.acl_name,self.saas_application_name,self.saas_application_name))
                #sess.execute('access-list %s 10 permit matchstr application:%s,dscp:be,protocol:ip,src_ip:0.0.0.0/0,dst_ip:%s/24,dst_service:%s' % (self.acl_name,self.saas_application_name if self.beyond816 else 'https',self.tga_src_ip,self.saas_application_name))
            else:
                self.step.genStep("Add a ACL policy rule on appliance %s" % app)
                sess.execute(('access-list %s 10 permit matchstr application:%s,dscp:be,protocol:ip,src_ip:%s/24,dst_ip:0.0.0.0/0,dst_service:%s') % (self.acl_name,self.saas_application_name if self.beyond816 else 'https',self.tga_src_ip,self.saas_application_name))
        time.sleep(3)

    def test_AVCSaasAclWithAppInterfaceProtocolDscpIpPort(self):
        self.systemVxoaAvcDomainTemp()
