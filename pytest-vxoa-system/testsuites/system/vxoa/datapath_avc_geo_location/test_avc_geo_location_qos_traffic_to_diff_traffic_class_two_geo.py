import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route_min_reg,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_qos_traffic_to_diff_traffic_class_two_geo
]
class TestAVCGeoLocationQosTrafficToDiffTrafficClassTwo(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4496:Verify QOS (2 GEO Location) can be used to classify the Geo traffic to different traffic classes
    #Using 4 dest port inroute mode lan0, wan0, lan1, wan1, create a tunnel for each wan interface, create 2 ACL's with different Geo names in each, use the ACLs in seperate Qos policies to specify different traffic classes, verify it can be used to classify the Geo traffic to specific traffic class's per WAN QOS, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.acl_name2 = genRandomChar("alphabet", 8)
        self.lan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.wan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.lan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]
        self.wan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]
        self.geo_location2 = self.drive_data['geo_location'][1] #China

    #Create IPSec Tunnel between SP1 and SP2
    def createIPSecTunnels(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create two tunnels on appliance A and B.')
        tunnel_names = ['a2bwan0', 'a2bwan1', 'b2awan0', 'b2awan1']
        tunnels_info = [
            # [Tunnel Alias, Local IP, Remote IP]
            ['a2bwan0', self.spa_wan0, self.spb_wan0],
            ['a2bwan1', self.spa_wan1, self.spb_wan1],
            ['b2awan0', self.spb_wan0, self.spa_wan0],
            ['b2awan1', self.spb_wan1, self.spa_wan1]
        ]
        for i in range(2):
            self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto gre" % (
                tunnels_info[i][0], tunnels_info[i][1], tunnels_info[i][2]))
            self.spsessions[0].execute("interface tunnel %s ipsec preshared-key 12345678" % tunnels_info[i][0])
            self.spsessions[0].execute("interface tunnel %s ipsec enable" % tunnels_info[i][0])
            self.spsessions[0].execute("interface tunnel %s admin up" % tunnels_info[i][0])

        for i in range(2, 4):
            self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto gre" % (
                tunnels_info[i][0], tunnels_info[i][1], tunnels_info[i][2]))
            self.spsessions[1].execute("interface tunnel %s ipsec preshared-key 12345678" % tunnels_info[i][0])
            self.spsessions[1].execute("interface tunnel %s ipsec enable" % tunnels_info[i][0])
            self.spsessions[1].execute("interface tunnel %s admin up" % tunnels_info[i][0])
        return tunnel_names

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name,app,self.geo_location))
            sess.execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name,self.geo_location))

            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name2,app,self.geo_location2))
            sess.execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name2,self.geo_location2))
        time.sleep(3)

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name, app))
            sess.execute('qos-map map1 10 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos %s wan-qos %s' %(self.lan_dscp_configured, self.wan_dscp_configured))
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name2, app))
            sess.execute('qos-map map1 20 match acl %s' % self.acl_name2)
            sess.execute('qos-map map1 20 set traffic-class 2 lan-qos %s wan-qos %s' %(self.lan_dscp_configured2, self.wan_dscp_configured2))
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            tunnel_0 = self.tunnelName[0]
            tunnel_1 = self.tunnelName[1]
            if i != 0:
                tunnel_0 = self.tunnelName[2]
                tunnel_1 = self.tunnelName[3]
            sess.execute('route-map map1 10 match acl %s' % self.acl_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % tunnel_0)
            sess.execute('route-map map1 20 match acl %s' % self.acl_name2)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % tunnel_1)
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))



    def test_AVCGeoLocationQosTrafficToDiffTrafficClassTwo(self):
        self.systemVxoaAvcDomainTemp()

