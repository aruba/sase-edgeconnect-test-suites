import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_link_aggregation,
    pytest.mark.test_tc_08_link_aggregation_blan0_bwan0_bridge_mode
]
class TestLinkAggregationbwan0blan0BridgeMode(SystemLinkAggregationTemp, TestCase):
    """
    VXOA-60327: verify link aggregation in bridge mode.
    feature: Link Aggregation
    author: rbaranwal
    """

    def init(self):
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tg_datapath_interface = 'bond0'
        self.tg_datapath_ip = self.tg_client['datapath_ip']
        self.orig_channelgroup = self.getChannelGroup(self.sp1)
        self.orig_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sp1)

    def switchMode(self):
        self.step.genStep("Change to bridge mode on appliance")
        self.allspsessions[0].execute("system mode bridge ip %s 255.255.255.0 nexthop %s"%(self.appliance_wan0_ip, self.__getNextHop(self.appliance_wan0_ip)))
        self.allspsessions[0].execute("interface bwan0 label 1")
        self.allspsessions[0].execute("write memory")
        # Because of bug 31783, flowing steps were added.
        time.sleep(90)
        self.reboot()
        self.allspsessions[0] = ApplianceSession(self.sps[0])
        self.spsession[self.sps[0]['name']] = self.allspsessions[0]

    def __getNextHop(self, ip):
        return '.'.join(re.split(r'\.',ip)[0:3]) + ".1"

    # def getOrigModeConfig(self):
    #     return filter(lambda x: 'system rout' in x, self.sps[0]['init_script'].split('\r\n'))

    def __generateTgIp(self,ip_sp, ip_tg):
        return '.'.join(re.split(r'\.',ip_sp)[0:3]) + "." + re.split(r'\.',ip_tg)[3]

    def restoreTgNetwork(self):
        self.tg_client['tgsess'].execute("ifconfig %s %s netmask 255.255.255.0" % (self.tg_datapath_interface, self.tg_datapath_ip))
        self.tg_client['tgsess'].execute("ip route del default via %s dev bond0" % self.appliance_wan0_ip)
        self.tg_client['tgsess'].execute("ip route add default via %s dev bond0" % self.__generateTgIp(self.tg_datapath_ip, self.appliance_wan0_ip))


    def configTgNetwork(self):
        self.step.genStep("Change tga network configuration:")
        tgsess = self.tg_client['tgsess']
        self.tg_client['datapath_ip'] = self.__generateTgIp(self.appliance_wan0_ip,self.tg_datapath_ip)
        self.source_ip = self.tg_client['datapath_ip']
        tgsess.execute("ifconfig %s %s netmask 255.255.255.0" % (self.tg_datapath_interface, self.tg_client['datapath_ip']))
        response = tgsess.execute("ip route")
        self.step.genInfo(response)
        self.routeCmds_tg1 = [x for x in response.splitlines() if 'default via' in x]
        for cmd in self.routeCmds_tg1:
            printCliError(tgsess.execute("ip route del %s" % cmd))

        ret = tgsess.execute("ip route add default via %s dev bond0" % self.appliance_wan0_ip)
        self.step.genInfo(ret)

    def reboot(self):
        self.step.genStep("Reboot appliance.")
        response = self.allspsessions[0].execute("reboot")
        if "save first" in response:
            self.allspsessions[0].execute("yes")
        time.sleep(15)
        session.waitForAppliancesToReboot([self.allspsessions[0]])
        self.allspsessions[0].close()
        self.step.genInfo("Sleep 90 seconds.")
        time.sleep(90)


    def test_tc_08_link_aggregation_blan0_bwan0_bridge_mode(self):
        self.del_interface(self.sp1, "blan0")
        self.del_interface(self.sp1, "bwan0")
        self.deleteChannelGroup(channel_group="blan0")
        self.deleteChannelGroup(channel_group="bwan0")
        self.AddChannelGroup(channel_group="blan0", portlist=self.blan0_param['portlist'])
        self.AddChannelGroup(channel_group="bwan0", portlist=self.bwan0_param['portlist'])

        channelgroups = self.getChannelGroup()
        assert_true('blan0' in channelgroups)
        assert_true(channelgroups['blan0']['portlist'] == self.blan0_param['portlist'])
        assert_true('bwan0' in channelgroups)
        assert_true(channelgroups['bwan0']['portlist'] == self.bwan0_param['portlist'])


        #self.orig_config = self.getOrigModeConfig()
        self.switchMode()
        self.configTgNetwork()
        self.enableSubnetSharing(self.sps)
        BIOdetail = {'name': "Catchall",
                     "useBackupOnBrownout": True, 'brownoutThresholds': {'loss': 0.0, 'jitter': 0, 'latency': 0},
                     'wanPorts': {"primary": ['1'], "backup": []},
                     'boostTraffic': True,
                     'bondingPolicy': 1,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"]},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(BIO="Catchall", sps=[self.sp1, self.sp2])

        self.verifyTunnelsUpCount(self.allspsessions, max_tun=2, loops=60, passthroughinclude=False)

        self.sendallTraffic(src=self.tg_client['name'], dst=self.tg_server['name'], src_ip=self.source_ip, dst_ip=self.dst_ip,
                            tcp_ports=[2345], ping=False, tcp_traffic_duration=500)
        self.step.genInfo("Waiting for 60 secs")
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.ol_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.ol_name
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'tcp'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=2345, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.abortTraffic()

        self.sendallTraffic(src=self.tg_client['name'], dst=self.tg_server['name'], src_ip=self.src_ip,
                            dst_ip=self.dst_ip, ping=False,
                            udp_ports=[2345], udp_traffic_duration=500)
        self.step.genInfo("Waiting for 60 secs")
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.ol_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.ol_name
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'udp'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=2345, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.abortTraffic()

        self.sendallTraffic(src=self.tg_client['name'], dst=self.tg_server['name'], src_ip=self.src_ip,
                            dst_ip=self.dst_ip)
        self.step.genInfo("Waiting for 60 secs")
        time.sleep(60)
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.ol_tunnel
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Egress interface',
             'value': 'Bonded Tunnel'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Overlay',
             'value': self.ol_name
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': 'icmp'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_client['datapath_ip'], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        self.abortTraffic()

        # bring down lan interface, and verify blan0 is still up
        for port in self.blan0_param['portlist'].split(','):
            self.down_interface(self.sp1, port)
            assert_true(self.getInterfacestatus(self.sp1, 'blan0'))
            self.up_interface(self.sp1, port)

        # bring down wan interface, and verify bwan0 is still up
        for port in self.bwan0_param['portlist'].split(','):
            self.down_interface(self.sp1, port)
            assert_true(self.getInterfacestatus(self.sp1, 'bwan0'))
            self.up_interface(self.sp1, port)

    def tearDown(self):
        self.abortTraffic()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.restoreTgNetwork()
        #map(lambda x: self.allspsessions[0].execute(x), self.orig_config)
        self.restore_deployment(sp=self.sp1)
        time.sleep(15)
        list(map(lambda x: x.execute("write memory"), self.allspsessions))
        self.reboot()
