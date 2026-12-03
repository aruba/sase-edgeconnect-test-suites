import pytest
import re
import time

import future.backports.socketserver
from conftest import assert_false, assert_true
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
#from templates.vxoa.system_vxoa_multicast2_temp import SystemVxoaMulticast2Temp


pytestmark = [
    pytest.mark.test_multicast_te_1005,
    pytest.mark.test_02_multicast_te_1005
]
class Test02MulticastTe1005(SystemVxoaMulticastTe1005Temp, TestCase):
    """
    VXOA-61737: Validate the multicast group filtering allowed group with stream replication to multiple sites with
    Ecorg appliance as both RP and FHR
    1. Configure the Address group to allow the multicast traffic group
    2. Configure multicast with the group filtering enabled
    3. Start multicast join
    4. Verify multicast routes
    5. Start multicast traffic
    6. Check routes and verify traffic
    Features covered: Multicast, PIM, IGMP
    author: bharath.g-m
    """

    def init(self):
        self.traffic_src_sess = self.tgs[1]['tgsess']
        self.traffic_dst_sess = self.tgs[0]['tgsess']
        self.multicast_address_group = self.drive_data['multicast_address_group']
        self.mcast_nw = self.drive_data['mcast_nw']
        self.mcast_group = self.drive_data['mcast_group'][0]

    def test_02_multicast_te_1005(self):
        self.add_loopback(sps=[self.sps[2]], interface=self.loopbackint, ip=self.loopbackip, mask=self.loopbackmask)
        # Display sh pim internal stats
        self.spsessions[0].execute("show pim internal stats")
        self.spsessions[1].execute("show pim internal stats")
        self.spsessions[0].execute("sh pimlite adjacencies all")
        self.spsessions[1].execute("sh pimlite adjacencies all")

        self.step.genStep("Join multicast group %s from %s" % (self.mcast_group, self.tgs[0]['name']))
        self.mcast_grp_join(self.tgs[0]['tgsess'], self.mcast_group)
        time.sleep(60)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[0]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan2'}]
        self.verify_mcast_routes(self.sps[0], route_list)
        self.step.genStep("Verify multicast routes on %s before starting multicast stream" % self.sps[1]['name'])
        route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
        self.verify_mcast_routes(self.sps[1], route_list)

        # Display sh pim internal stats
        self.spsessions[0].execute("show pim internal stats")
        self.spsessions[1].execute("show pim internal stats")
        self.spsessions[0].execute("sh pimlite adjacencies all")
        self.spsessions[1].execute("sh pimlite adjacencies all")

        self.step.genStep("Start multicast stream for group %s" % self.mcast_group)
        self.send_mcast_traffic(self.tgs[1]['tgsess'], mcast_group=self.mcast_group, timeout=10)
        self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[0]['name'])
        self.step.genInfo("LHR has ECMP routes to FHR choice made dynamically")
        try:
            route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan2'},
                          {'group': self.mcast_group, 'source': self.tb_para['tgd1-eth1'], 'inIntf': 'pim0',
                           'outIntfList': 'lan2'}]
            self.verify_mcast_routes(self.sps[0], route_list, iterations=10, interval=5)
        except:
            route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': 'pim0', 'outIntfList': 'lan2'},
                          {'group': self.mcast_group, 'source': self.tb_para['tgd1-eth1'], 'inIntf': 'pim2',
                           'outIntfList': 'lan2'}]
            self.verify_mcast_routes(self.sps[0], route_list, iterations=10, interval=5)

        try:
            self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
            route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'},
                          {'group': self.mcast_group, 'source': self.tb_para['tgd1-eth1'], 'inIntf': 'lan0',
                           'outIntfList': 'pim1'}]
            self.verify_mcast_routes(self.sps[1], route_list, iterations=10, interval=5)
        except:
            self.step.genStep("Verify multicast routes on %s after starting multicast stream" % self.sps[1]['name'])
            route_list = [{'group': self.mcast_group, 'source': '*', 'inIntf': ' ', 'outIntfList': 'pim1'}]
            self.verify_mcast_routes(self.sps[1], route_list, iterations=10, interval=5)
            route_list = [{'group': self.mcast_group, 'source': self.tb_para['tgd1-eth1'], 'inIntf': 'lan0',
                           'outIntfList': 'pim1'}]
            self.verify_mcast_routes(self.sps[2], route_list, iterations=10, interval=5)

        # Display sh pim internal stats
        self.spsessions[0].execute("show pim internal stats")
        self.spsessions[1].execute("show pim internal stats")
        time.sleep(60)
        output0 = self.spsessions[0].execute("sh pimlite adjacencies all")
        LHR_remote_hostname_initial = re.findall('Remote-Hostname (.*)\r', output0)

        i=0
        for i in range(48):
            output0 = self.spsessions[0].execute("sh pimlite adjacencies all")
            output1 = self.spsessions[1].execute("sh pimlite adjacencies all")
            output2 = self.spsessions[2].execute("sh pimlite adjacencies all")

            LHR_remote_hostname = re.findall('Remote-Hostname (.*)\r', output0)
            FHR1_peer_hostname = re.findall('peer (.*) peerindex', output1)
            FHR2_peer_hostname = re.findall('peer (.*) peerindex', output2)

            # LHR can choose either of RP or the other
            if LHR_remote_hostname_initial[0] == self.sps[1]['name'] :
                assert_true(LHR_remote_hostname[0]==self.sps[1]['name'] and
                            LHR_remote_hostname==LHR_remote_hostname_initial,
                            "In LHR Remote Hostname check Once selected should not change")
                assert_true(self.sps[0]['name'] in FHR1_peer_hostname, "In FHR1 peer hostname check")
            else:
                assert_true(LHR_remote_hostname[0]==self.sps[2]['name'] and
                            LHR_remote_hostname==LHR_remote_hostname_initial,
                            "In LHR Remote Hostname check Once selected should not change")
                assert_true(self.sps[0]['name'] in FHR2_peer_hostname, "In FHR2 peer hostname check")
            time.sleep(5)

    def tearDown(self):
        # Stop traffic stream on src tg and igmp join on receiver tg
        self.step.genInfo("Stop the traffic")
        # self.abortTraffic()