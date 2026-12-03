import pytest
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.systemtest_multicast2,
    pytest.mark.test_12_verify_spt_switchover_on_lhr
]
class Test12VerifySptSwitchoverOnLhr(SystemVxoaMulticast2Temp, TestCase):
    """
    Validate SPT switch over on LHR's
    VXOA-62065  Validate SPT switch over on LHR's
    author: lab_user
    """

    def init(self):
        self.traffic_src_sess = self.tgs[2]['tgsess']
        self.traffic_dst_sess = self.tgs[3]['tgsess']

    def test_12_verify_spt_switchover_on_lhr(self):
        self.step.genStep("Enable multicast and ecvb-lan0-ip (%s) as rp on %s, %s and %s" %
                          (self.tb_para['ecvb-lan0-ip'], self.sps[0]['name'], self.sps[1]['name'], self.sps[2]['name']))
        self.config_multicast(sp=self.sps[0], rp=self.tb_para['ecvb-lan0-ip'], intf_list=["lan2", "wan0"])
        self.config_multicast(sp=self.sps[1], rp=self.tb_para['ecvb-lan0-ip'], intf_list=["lan0", "wan0"])
        self.config_multicast(sp=self.sps[2], rp=self.tb_para['ecvb-lan0-ip'], intf_list=["lan0", "wan0"])

        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[4]['name']))
        self.mcast_grp_join(self.tgs[4]['tgsess'], self.mcast_group)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        #self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[1]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        #self.verify_mcast_routes(self.sps[1], route_list)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[2]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        #self.verify_mcast_routes(self.sps[2], route_list)

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[2]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'], 'inIntf': 'lan2', 'outIntfList': 'pim1'}]
        #self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'] , 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        #self.verify_mcast_routes(self.sps[1], route_list)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[2]['name'])
        route_list =[{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan0'},
                     {'group': self.mcast_group, 'source': self.tb_para['tga3-eth1'] , 'inIntf': 'pim0', 'outIntfList': 'lan0'}]
        #self.verify_mcast_routes(self.sps[2], route_list)

        # TBA: write method for parsing sh piml adjacency and verify on ecva and ecvb
        # Verify traffic counters / flow details

    def tearDown(self):
        self.step.genStep("Stop traffic stream on src tg and igmp join on receiver tg")
        self.abortTraffic()
        self.unconfig_multicast(sp=self.sps[0], rp=self.tb_para['ecvb-lan0-ip'], intf_list=["lan2", "wan0"])
        self.unconfig_multicast(sp=self.sps[1], rp=self.tb_para['ecvb-lan0-ip'], intf_list=["lan0", "wan0"])
        self.unconfig_multicast(sp=self.sps[2], rp=self.tb_para['ecvb-lan0-ip'], intf_list=["lan0", "wan0"])


