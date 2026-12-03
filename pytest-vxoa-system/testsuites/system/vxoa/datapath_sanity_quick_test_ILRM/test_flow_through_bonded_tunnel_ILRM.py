import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.sanity_quick_test_ILRM,
    pytest.mark.test_flow_through_bonded_tunnel_ILRM
]
class TestFlowThroughBondedTunnel(FlowsHelpers, TestCase):
    """
    VXOA-47878: Verify flow could be transmitted via bonded tunnel

    author: Natasha
    """
    """
    From: Shyh-Pei Yen
    Sent: Thursday, February 14, 2019 3:28 PM
    To: Pawan Singh; Joydeep Nagam; Manasa Godavarthi
    Subject: RE: sanity test to include bonded tunnel test
    
    Meeting summary:
    
    We will add the following to sanity test:
    
    1. Create ACL to direct traffic to bonded tunnel
    2. Existing test to create tunnel (underlay)
    3. Create bonded tunnel (using CLI) with previously created underlay tunnel
    4. Verify bonded tunnel is up
    5. Pass traffic to make sure traffic is going thru bonded tunnel
    6. Delete underlay tunnel thru REST API (nodejs will remove underlay tunnel from bonded tunnel)
    7. Verify that bonded tunnel no longer has any underlay tunnel
     
    I will provide:
    
    1. How to create bonded tunnel using CLI command
    2. Which REST API to delete underlay tunnel
    
    Bonded tunnel CLI commands:
    interface tunnel <bonded-tunname> create bonded-tunnel tag-name <tag> bonded-id <id>
    interface tunnel <bonded-tunname> bind-tunnel <underlay-tunname>
    
    REST API to delete tunnel:
    DELETE /tunnels/:id
    
    Thanks,
    Shyh-Pei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.step.genStep("Setup: Create appliances sessions.")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genStep("Setup: Create tgs sessions.")
        self.tgs_name = ['TGA', 'TGB']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        for i in range(0, len(self.tgs)):
            self.tgs[i]['datapath_ip'] = self.tb_para["%s-ETH1" % self.tgs_name[i]]
        self.tga = self.tgs[0]
        self.tgb = self.tgs[1]
        #self.tgs = createAllTgInfos()
        self.step.genStep("Setup: Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.underlay_tunnel_name = "underlay_tunnel_%s" % genRandomChar("alphabet", 5)
        self.bonded_tunnel_name = "bonded_tunnel_%s" % genRandomChar("alphabet", 5)
        self.acl_name = genRandomChar("alphabet", 8)
        self.skip_errors = False if os.getenv("SKIP_ERRORS") == 'FALSE' else True

    def test_flow_through_bonded_tunnel_ILRM(self):
        self.configOrchTunnels()
        self.__createUnderlayTunnel()
        self.__createBondedTunnel()
        self.__createRoutePoliciesWithACL()
        self.__sendAndTestFlows()
        self.__removeUnderlayTunnelAndVerify()

    def __sendAndTestFlows(self):
        self.step.genStep("Send icmp traffic from tga: %s to tgb: %s." % (self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        pinging(self.tgs[0], self.tgs[1])
        self.step.genStep("Send tcp traffic(port: 2011) from tga: %s to tgb: %s." % (
        self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['2011'], 'tcp')
        self.step.genStep("Send udp traffic(port: 2012) from tga: %s to tgb: %s." % (
        self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], ['2012'], 'udp')

        self.step.genStep("On spa, verify flows are generated and sent through bonded tunnel.")
        self.__verifyFlow('icmp', self.bonded_tunnel_name)
        self.__verifyFlow('tcp', self.bonded_tunnel_name)
        self.__verifyFlow('udp', self.bonded_tunnel_name)

    def __verifyFlow(self, protocol, tunnel):
        self.step.genStep("Verify one %s flow(src IP: %s, dst IP: %s) is sent through tunnel %s." % (protocol, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], tunnel))
        flows = applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows']
        self.step.genInfo("Raw flows rest data: %s." % flows)
        flows = [x for x in flows if sorted([self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]) == sorted([x[9], x[16]]) and protocol == x[26] and tunnel in x[27]]
        self.step.genInfo("Filtered flows rest data: %s." % flows)
        num = len(flows)
        assert_equal(num, 1, "%s %s flow is found, the number of the flow should be 1." % (num, protocol))

    def __createUnderlayTunnel(self):
        self.step.genStep("On spa, create underlay tunnel '%s' with local ip: %s, remote ip: %s." % (
        self.underlay_tunnel_name, self.tb_para['ECVA-WAN0'], self.tb_para['ECVB-WAN0']))
        self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto gre" % (
        self.underlay_tunnel_name, self.tb_para['ECVA-WAN0'], self.tb_para['ECVB-WAN0']))
        self.spsessions[0].execute("interface tunnel %s ipsec enable" % self.underlay_tunnel_name)
        self.spsessions[0].execute("interface tunnel %s admin up" % self.underlay_tunnel_name)

        self.step.genStep("On spb, create underlay tunnel '%s' with local ip: %s, remote ip: %s." % (
        self.underlay_tunnel_name, self.tb_para['ECVB-WAN0'], self.tb_para['ECVA-WAN0']))
        self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto gre" % (
        self.underlay_tunnel_name, self.tb_para['ECVB-WAN0'], self.tb_para['ECVA-WAN0']))
        self.spsessions[1].execute("interface tunnel %s ipsec enable" % self.underlay_tunnel_name)
        self.spsessions[1].execute("interface tunnel %s admin up" % self.underlay_tunnel_name)
        time.sleep(10)
        self.step.genStep("On spa, verify underlay tunnel '%s' is up within 30 seconds." % self.underlay_tunnel_name)
        assert_true(self.verifyTunnelUp(tunnel=self.underlay_tunnel_name, loops=7, interval=30), "Underlay tunnel doesn't come up in 30 seconds.")

    def __createBondedTunnel(self):
        self.step.genStep("On spa, create bonded tunnel '%s' (using CLI) with previously created underlay tunnel '%s'." % (self.bonded_tunnel_name, self.underlay_tunnel_name))
        self.spsessions[0].execute("interface tunnel %s create bonded-tunnel tag-name %s bonded-id %s" % (
        self.bonded_tunnel_name, self.bonded_tunnel_name, 1))
        self.spsessions[0].execute("interface tunnel %s bind-tunnel %s" % (self.bonded_tunnel_name, self.underlay_tunnel_name))
        self.spsessions[0].execute("interface tunnel %s admin up" % self.bonded_tunnel_name)

        self.step.genStep("On spb, create bonded tunnel '%s' (using CLI) with previously created underlay tunnel '%s'." % (self.bonded_tunnel_name, self.underlay_tunnel_name))
        self.spsessions[1].execute("interface tunnel %s create bonded-tunnel tag-name %s bonded-id %s" % (
        self.bonded_tunnel_name, self.bonded_tunnel_name, 1))
        self.spsessions[1].execute("interface tunnel %s bind-tunnel %s" % (self.bonded_tunnel_name, self.underlay_tunnel_name))
        self.spsessions[1].execute("interface tunnel %s admin up" % self.bonded_tunnel_name)
        time.sleep(10)
        self.step.genStep("On spa, verify bonded tunnel '%s' is up within 30 seconds." % self.bonded_tunnel_name)
        assert_true(self.verifyTunnelUp(tunnel=self.bonded_tunnel_name, loops=7, interval=30), "Bonded tunnel doesn't come up in 30 seconds.")

    def __removeUnderlayTunnelAndVerify(self):
        self.step.genStep("On spa and spb, delete the created underlay tunnel using REST api.")
        list(map(lambda x: applianceRestDeleteBySp(RestURL.TUNNELS + "/" + self.underlay_tunnel_name, x), self.sps))
        self.step.genStep("Sleep 10 seconds.")
        time.sleep(10)

        self.step.genStep("On spa, verify underlay tunnel is removed from the bonded tunnel and the status of bonded tunnel is down.")
        bonded_tunnel_info = self.spsessions[0].execute("show tunnel %s" % self.bonded_tunnel_name)
        assert_false(re.findall(r"%s" % self.underlay_tunnel_name, bonded_tunnel_info), "Underlay tunnel still exists.")
        assert_true(re.findall(r"Oper.*Down", bonded_tunnel_info), "Bonded tunnel status is still up.")

    def __createRoutePoliciesWithACL(self):
        self.step.genStep("On spa, add route policy with ACL(src ip subnet: %s/32, dst ip subnet: %s/32) to direct traffic to the bonded tunnel %s." % (self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], self.bonded_tunnel_name))
        self.spsessions[0].execute("access-list %s 10 permit matchstr src_ip:%s/32,dst_ip:%s/32" % (self.acl_name, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
        self.spsessions[0].execute("route-map map1 10 match acl %s" % self.acl_name)
        self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % self.bonded_tunnel_name)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.step.genStep("Abort traffic.")
            pingAbort(self.tgs[0])
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            self.step.genStep("Delete all route policies.")
            deleteRoutePolicies(self.spsessions[0])
            self.step.genStep("Delete acl.")
            self.spsessions[0].execute("no access-list %s" % self.acl_name)
            self.step.genStep("Setup: Delete all tunnels.")
            deleteTunnel(self.spsessions)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def configOrchTunnels(self):
        self.step.genStep("Create a passthrough tunnel that is exepected to be created when the appliances are discovered by Orch")
        interface = ["LAN0", "WAN0"]
        for i, session in enumerate(self.spsessions):
            if "ECVA" in self.spsessions[i].hostname:
                appliance = "ECVA"
            else:
                appliance = "ECVB"
            for j, intf in enumerate(interface, start=1):
                cmd = [f'interface tunnel passThrough_{j} create {self.tb_para[f"{appliance}-{intf}"]} 0.0.0.0 100 auto no_encap',
                   f'interface tunnel passThrough_{j} admin up',
                   f'interface tunnel passThrough_{j} alias Passthrough_{intf.lower()}',
                   f'interface tunnel passThrough_{j} control-packet dscp be',
                   f'interface tunnel passThrough_{j} gms-marked',
                   f'interface tunnel passThrough_{j} gre-protocol 2048',
                   f'interface tunnel passThrough_{j} max-bandwidth 0',
                   f'interface tunnel passThrough_{j} nat-mode none',
                   f'interface tunnel passThrough_{j} packet coalesce enable',
                   f'interface tunnel passThrough_{j} packet coalesce wait 0',
                   f'interface tunnel passThrough_{j} packet fec disable',
                   f'interface tunnel passThrough_{j} packet fec ratio 1:10',
                   f'interface tunnel passThrough_{j} packet reorder wait 100',
                   f'interface tunnel passThrough_{j} peer-name unassigned',
                   f'interface tunnel passThrough_{j} tag-name {intf.lower()}',
                   f'interface tunnel passThrough_{j} threshold fastfail disable',
                   f'interface tunnel passThrough_{j} threshold fastfail-wait base-ms 150',
                   f'interface tunnel passThrough_{j} threshold fastfail-wait rtt-x 2',
                   f'interface tunnel passThrough_{j} threshold jitter 0',
                   f'interface tunnel passThrough_{j} threshold latency 0',
                   f'interface tunnel passThrough_{j} threshold loss 0.000000',
                   f'interface tunnel passThrough_{j} threshold retry-count 30',
                   f'interface tunnel passThrough_{j} udp-flow 256',
                   f'interface tunnel passThrough_{j} udp-port 4163']
            list([session.execute(x, timeout=60) for x in cmd])
            session.execute("write mem")
        time.sleep(20)




    def addOrchConfig(self):
        self.step.genStep("Adding Orch config")
        for i, session in enumerate(self.spsessions):
            cmds = [x for x in self.sps[i]['orch_config']]
            list([session.execute(x, timeout=60) for x in cmds])
            session.execute("write mem")
        time.sleep(30)