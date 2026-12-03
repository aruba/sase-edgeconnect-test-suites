import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_route_policy_path_from_default_to_loadbalance
]
class TestFlowReclassificationWorksWithRoutePolicyPathFromDefaultToLoadbalance(FlowsHelpers,TestCase):
    """
    VXOA-27965: Change Path from default to load balance, verify flow gets re-classified in 60 sec
    author: yye
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.priority1 = self.drive_data['priority'][0]
        self.protocol = self.drive_data['protocol'][1]
        #self.periodValue = self.drive_data['defaultPeriod'][0]
        self.periodValue = 60
        self.duration = int(self.periodValue)
        self.ports = list(range(5001, 5009))
        for i in range(len(self.ports)):
            self.ports[i] = str(self.ports[i])
        self.destination1 = self.drive_data['destination'][3]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.path2='balance'
        self.destination1 = self.drive_data['destination'][3]
        self.tunnels=self.createIPSecTunnels()
        for i in range(2):
            self.verifyTunnelUp(tunnel=self.tunnels[i])
        self.tunnel1 = self.tunnels[0]
        self.tunnel2 = self.tunnels[1]
        self.configSubnetSharing('enable')
        self.total_of_flows=len(self.ports)
        self.deviation = 0.1


    #Create IPSec Tunnel between SP1 and SP2
    def createIPSecTunnels(self):
        spa_wan0 = self.tb_para['SP1_APPIP']
        spb_wan0 = self.tb_para['SP2_APPIP']
        spa_wan1 = self.tb_para['SP3_APPIP']
        spb_wan1 = self.tb_para['SP4_APPIP']
        interfacesPairs = [[spa_wan0, spb_wan0],[spa_wan1, spb_wan1]]
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create two tunnels on appliance A and B.')
        tunnel_names = []
        int_pairs = interfacesPairs
        k=1
        for i,sess in enumerate(self.spsessions):
            hostname = re.findall(r'Hostname: (\S*)', sess.execute("show hosts"))[0]
            for pair in int_pairs:
                local_ip = pair[0] if i == 0 else pair[1]
                remote_ip = pair[1] if i == 0 else pair[0]
                tunnel_name = "%s_%s_to_%s" % (hostname, local_ip, remote_ip)
                tunnel_name=tunnel_name.replace('.','_')
                tunnel_names.append(tunnel_name)
                tunnel_Ui="tunnelUi_%s"%(k)

                if compareApplianceVersion(self.spsessions[0], "8.2.0"):
                    auto3_tunnel={tunnel_Ui:{"alias":tunnel_name,"mode":"ipsec","source":local_ip,"destination":remote_ip,"admin":"up","pkt":{"fec_enable_str":"disable","reorder_wait":100,"fec_reset_intvl":10,"fec_max_ratio":10,"fec_min_ratio":0},"threshold":{"retry_count":30,"fastfail":0,"latency":0,"loss":0,"jitter":0,"fastfail-wait-base":150,"fastfail-wait-rtt":2},"ctrl_pkt":{"dscp":"be"},"auto_mtu":True,"max_bw_auto":True,"min_bw":100,"udp_dest_port":4163,"udp_flows":256,"ipsec_enable":True,"ipsec":{"security":{"ah":{"algorithm":"sha1"},"esp":{"algorithm":""}},"lifetime":360,"lifebytes":0,"pfs":True,"pfsgroup":"14","ike_aalg":"sha1","ike_ealg":"default","dhgroup":"14","ike_lifetime":360,"dpd_delay":300,"dpd_retry":5,"id_type":"address","id_str":"","exchange_mode":"main","ike_version":1,"ike_id_local":"","ike_id_remote":""},"ipsec_arc_window":"1024","presharedkey":lab_credentials.get('ipsec_psk')}}
                    if i == 0:
                        appliancePost("addMultipleTunnels", auto3_tunnel)
                    else:
                        appliancePost("addMultipleTunnels", auto3_tunnel, other_app='yes')
                else:
                    sess.execute("interface tunnel %s create %s %s" % (tunnel_name, local_ip, remote_ip))
                    sess.execute("interface tunnel %s ipsec enable" % tunnel_name)
                    sess.execute("interface tunnel %s admin up" % tunnel_name)
                k=k+1
        return tunnel_names


    def configSubnetSharing(self, status='enable'):
        for i,sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information'" % status)
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets'" % status)
            configLocalSubnetsSharing(sess, status)

    def configFlowReclassificationPeriod(self, periodValue, flag=True):
        self.step.genInfo('Get the OverlaysManagerSettings data')
        curData = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        autoReclassifySettings = {'enable': flag, 'autoReclassifyValues': periodValue}
        self.step.genStep('Set Enable to %s and flow re-classify period to %s on Orchestrator:' % (flag,periodValue))
        for key, d in list(autoReclassifySettings.items()):
            curData[key] = d
        self.step.genInfo(postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, curData))
        time.sleep(1)
        for i in range(10):
            self.step.genInfo('Loop [%s]----Check autoReclassifyValues: %s take effect on SPA' % ((i),periodValue))
            response = self.spsessions[0].execute('show running-config full')
            exp_line = 'system auto-policy-lookup interval %s' % periodValue
            if exp_line in response :
                break
            else:
                time.sleep(5)
        assert_true(exp_line in response)

    def configRoutePolicies(self, protocol,destination,priority):
        deleteRoutePolicies(self.spsessions[0])
        self.step.genInfo('Add a rule with protocol: %s, destination: %s, priority: %s' % (protocol,destination,priority))
        self.spsessions[0].execute("route-map map1 %s match protocol %s any any" % (priority,protocol))
        self.spsessions[0].execute("route-map map1 %s set auto-optimize if-down pass-through" % priority)
        time.sleep(5)

    def sendTraffic(self,duration):
        self.step.genInfo('Aborting Traffic:')
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowsCount(expected=0, loops=35, ports=self.ports))
        self.step.genStep('Generate Traffic:')
        for port in self.ports:
            sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [port], protocol=self.protocol, bw='5M',duration=duration)
            time.sleep(2)

    def verifyFlowsBeforeReclassfication(self):
        num_tunnel1 = 0
        num_tunnel2 = 0
        self.flows=self.getFlows([17,27], ports=self.ports)
        self.step.genInfo('get flows info: %s' % self.flows)
        for i in range(len(self.flows)):
            if self.tunnel1 in self.flows[i]:
                num_tunnel1=num_tunnel1+1
            elif self.tunnel2 in self.flows[i]:
                num_tunnel2 = num_tunnel2 + 1
        self.step.genInfo('num_tunnel1 is %s,num_tunnel2 is %s' % (num_tunnel1,num_tunnel2))
        assert_true(self.total_of_flows == num_tunnel1 or self.total_of_flows == num_tunnel2)

    def updateRoutePolicies(self):
        self.spsessions[0].execute("route-map map1 %s set auto-opt-%s if-down pass-through" % (self.priority1,self.path2))

    def verifyFlowsReclassficationWorks(self, loop=10):
        self.step.genInfo("Sleep %s seconds" % self.periodValue)
        time.sleep(self.periodValue)
        self.step.genInfo('Verify flows two tunnels are used after reclassification:')
        for i in range(loop):
            num_tunnel1 = 0
            num_tunnel2 = 0
            self.flows = self.getFlows([17,27], ports=self.ports)
            self.step.genInfo('Loop [%s]----check the number of flow use the tunnel1:%s and tunnels2:%s' % ((i), self.tunnel1,self.tunnel2))
            for i in range(len(self.flows)):
                if self.tunnel1 in self.flows[i]:
                    num_tunnel1 = num_tunnel1 + 1
                elif self.tunnel2 in self.flows[i]:
                    num_tunnel2 = num_tunnel2 + 1
            self.step.genInfo('num_tunnel1 is %s and num_tunnel2 is %s' % (num_tunnel1,num_tunnel2))
            if num_tunnel1 > 0 and num_tunnel2 > 0:
                flag = True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)

    def test_FlowReclassificationWorksWithRoutePolicyPathFromDefaultToLoadbalance(self):
        """
        Preconditions:
        1. Enable subnet sharing
        2. Create tunnels between the two appliances on Wan0/Wan1 interfaces:
        wan0 <-> wan0(e.g. SEL4-VX1000A_<redacted-ip>_to_<redacted-ip>)
        wan1 <-> wan1(e.g. SEL4-VX1000A_<redacted-ip>_to_<redacted-ip>)
        Steps:
        1. Set the Auto Flow Re-Classify period to 180 seconds on appliances.
        2. Add a new Route Policy,set the destination to 'auto optimize'.
        3. Generate traffic:UDP(100 flows:one flow every 2 seconds).
        4. Verify 100 flows are on tunnels: 'SEL4-VX1000A_<redacted-ip>_to_<redacted-ip>'
        5. Update the route policy,set the path from 'default' to 'loadbalance'.
        6. Verify the flows are balanced on the two tunnels after Flows Reclassification.
        """
        self.configFlowReclassificationPeriod(self.periodValue)

        self.step.genStep('Add a new Route Policy,set the destination to: %s, priority to %s' % (self.destination1,self.priority1))
        self.configRoutePolicies(self.protocol,self.destination1,self.priority1)
        self.sendTraffic(self.duration)

        self.step.genStep('Check the original tunnel of the flow is: %s' % self.tunnel1)
        self.verifyFlowsBeforeReclassfication()

        self.step.genStep('Update the route policy:')
        self.updateRoutePolicies()

        self.verifyFlowsReclassficationWorks()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
            deleteRoutePolicies(self.spsessions[0])
            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)
            self.step.genInfo('Set flow re-classify period to default value %s on Orchestrator:' % self.drive_data['defaultPeriod'][0])
            self.configFlowReclassificationPeriod(self.drive_data['defaultPeriod'][0])
            self.configFlowReclassificationPeriod(self.drive_data['defaultPeriod'][0], False)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)