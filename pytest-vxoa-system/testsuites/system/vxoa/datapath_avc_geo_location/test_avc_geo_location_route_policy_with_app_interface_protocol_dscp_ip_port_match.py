import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route_min_reg,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_route_policy_with_app_interface_protocol_dscp_ip_port_match
]
class TestAVCGeoLocationRoutePolicyWithAppInterfaceProtocolDscpIpPortMatch(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4400:Route policy fields:Application, Interface, Protocol, DSCP, IP/Subnet, Port
    #Enter a dest GEO Location name in a route policy, verify, ACL fields: Application, Interface, Protocol, DSCP, IP/Subnet,Port, check CLI, logs for errors
    author: xkong
    """
    def configRoutePolicy(self):
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep("Add route policy rule on appliance %s, set Domain with %s" % (app, self.domain))
                sess.execute('route-map map1 10 match matchstr application:%s,dscp:be,protocol:ip,vlan:lan0,src_ip:%s/24,dst_ip:0.0.0.0/0,dst_geo:"%s"' % (self.app_definition_name,self.tgb_src_ip,self.geo_location))
            else:
                self.step.genStep("Add route policy rule on appliance %s, set Domain with %s" % (app, self.domain))
                sess.execute('route-map map1 10 match matchstr application:%s,dscp:be,protocol:ip,vlan:lan0,src_ip:0.0.0.0/0,dst_ip:%s/24,dst_geo:"%s"' % (self.app_definition_name,self.tgb_src_ip,self.geo_location))
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def test_AVCGeoLocationRoutePolicyWithAppInterfaceProtocolDscpIpPortMatch(self):
        self.systemVxoaAvcDomainTemp()
