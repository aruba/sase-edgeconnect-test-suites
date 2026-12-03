import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_pvx100systest4,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_FlowReclassificationDoesnotWorkWithOverlayBoostLicenseEnabled
]
class TestFlowReclassificationDoesnotWorkWithOverlayBoostLicenseEnabled(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28229: Change Boost license to be enabled on overlay page, flow re-classification does not work.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.sys_mode = ['bridge', 'router']
        #priority,10,30,5,default,20000
        self.priority1 = self.drive_data['priority'][4]
        self.priority2 = self.drive_data['priority'][4]
        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][0]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.boost_bw = int(applianceGet(RestURL.DEPLOYMENT)['sysConfig']['license']['ecBoostBW'])
        self.sp_hostnames = ['SYSTEST4-ECVA','SYSTEST4-ECVB']
        self.apps=getGmsRestSession(GmsRestURL.APPLIANCE)
        self.sp_nepks = []
        for hostname in self.sp_hostnames:
            resluts=[x for x in self.apps if x['hostName'] == hostname]
            if resluts == []:
                continue
            sp_nepk=resluts[0]['nePk']
            self.sp_nepks.append(sp_nepk)
        self.step.genInfo('nepks list are %s' % self.sp_nepks)
        self.overlay_flag = 'yes'
        self.acl_name = genRandomChar("alphabet", 8)
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.boostTraffic = 'True'
        deleteTunnel(self.spsessions)
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")
        self.drive_data['wan_labels'][0] = "MPLS"

    def __AddSubnetForSystest4OnSpb(self):
        self.step.genStep("Add subnet(tgb.eth1) for systest4 On SPB")
        tg_subnet = re.findall(r'.*\.', self.tb_para["TG2_DPIP"])[0] + '0/24'
        if self.beyond821:
            self.spsessions[1].execute('subnet %s' % tg_subnet)
        else:
            self.spsessions[1].execute('subnet %s advertize enable' % tg_subnet)

    def __deleteAllACLPolicies(self):
        self.step.genInfo('Delete ACL policy on SPA:')
        response = self.spsessions[0].execute("show access-list")
        acl = re.findall(r'ACL (.*) configuration', response)
        list(map(lambda x: self.spsessions[0].execute("no access-list %s" % x), acl))

    def __configACLPolicy(self):
        self.__deleteAllACLPolicies()
        self.step.genStep("Add a ACL %s, set protocol with %s" % (self.acl_name,self.protocol))
        for sess in self.spsessions:
            sess.execute('access-list %s 10 permit matchstr protocol:%s' % (self.acl_name,self.protocol))
        time.sleep(3)

    def __setBoostBandwidth(self, bw, switch='enable'):
        self.step.genStep('Set boost bandwidth to %s kbps' % bw)
        for sess in self.spsessions:
            sess.execute('system eclicense boost bandwidth %s' % bw)
            sess.execute('system eclicense boost %s' % switch)
        self.step.genStep("Wait for 10 secs.")
        time.sleep(10)

    def sendTraffic(self):
        self.step.genInfo('Aborting Traffic:')
        #abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        assert_true(self.verifyFlowsCount(expected=0, loops=35, ports=self.port))
        self.step.genStep('Generate Traffic:')
        #sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], self.port, protocol=self.protocol,duration=self.duration)
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.port)
        time.sleep(5)
        self.step.genInfo('Verify Flow Count is 1:')
        assert_true(self.verifyFlowsCount(expected=1,ports=self.port))

    def __configLabelsOnSP(self):
        self.step.genStep('Get Interface labels from GMS and push labels to appliances')
        gmsrest = GmsRest()
        gmsrest.pushLabels()
        self.step.genInfo('Configure interface labels on SYSTEST4-ECVA')
        """ Note: These configuration just for pvx100systest4 testbed """
        for i, sess in enumerate(self.spsessions):
            if self.sys_mode[i] == 'bridge':
                sess.execute("interface lan0 label %s" % self.lan_labels[self.drive_data['lan_labels'][0]])
                sess.execute("interface wan0 label %s" % self.wan_labels[self.drive_data['wan_labels'][0]])
            elif self.sys_mode[i] == 'router':
                script = self.sps[i]['init_script'].split('\r\n')
                create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
                self.step.genInfo('create_cmd are %s' % create_cmd)
                route_name = create_cmd[0].split()[2]
                ip1 = create_cmd[0].split()[4]
                #ip2 = create_cmd[1].split()[4]
                sess.execute("system router %s ip %s label %s" % (route_name,ip1,self.wan_labels[self.drive_data['wan_labels'][0]]))

    def before(self):
        self.__AddSubnetForSystest4OnSpb()

        self.__configLabelsOnSP()

        self.__configACLPolicy()

        self.__setBoostBandwidth(self.boost_bw)

        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' with Match Traffic set as ACL %s,boostTraffic to %s and apply it to appliances." % (ol, self.acl_name, self.boostTraffic))
        data = {"name": ol, "match": {"acl": self.acl_name},
                "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": []},
                "boostTraffic": self.boostTraffic
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        #overlay_data = {"1": self.sp_nepks}
        overlay_data = []
        for nepk in self.sp_nepks:
            overlay_data.append({"nePk": nepk, "overlayId": "1"})
        #self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, overlay_data)

        self.step.genStep('Check and verify underlay and overlay tunnels are created and up/active.')
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

        self.step.genInfo("Verify route policies with priority 20000 are applied by overlay.")
        result=self.spsessions[0].execute("show route-map map1 %s" % self.priority1)
        assert_true(ol in result)

    def configRoutePolicies(self, protocol,destination,priority):
        pass

    def verifyFlowsBeforeReclassfication(self,loop=5):
        flag = False
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify flow is matched with the new overlay. Check the priority of route policy in use should be %s' % ((i),self.priority1))
            details = self.getFlowDetailRest(val= self.port[0])
            if 'Priority in Map (ACL)' in details['General']['Route']:
                act_priority = details['General']['Route']['Priority in Map (ACL)']
            else:
                act_priority = details['General']['Route']['Priority in Map']

            if "Optimization" in list(details['General'].keys()):
                details_opt = details['General']['Optimization']
            if "Optimization" in list(details.keys()):
                details_opt = details['Optimization']['Optimization']

            self.step.genInfo('Excepted Route policy priority: %s,Optimization is \'Yes\'. Actual Route policy priority: %s,Optimization is %s' %(self.priority1, act_priority, details_opt['TCP Acceleration Status']))
            if ("20000" in act_priority or "20001" in act_priority) and details_opt['TCP Acceleration Status'] == 'Yes':
                flag=True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['General']['Stats']['Flow ID'])
        return details['General']['Stats']['Flow ID']

    def updateRoutePolicies(self):
        self.step.genInfo('Add a Route policy rule with priority: 10')
        for i, sess in enumerate(self.spsessions):
            sess.execute("route-map map1 10 match matchstr any")
            sess.execute("route-map map1 10 set auto-optimize if-down pass-through")
        self.step.genInfo('waiting for sleep: 10s')
        time.sleep(10)

    def verifyFlowsReclassficationWorks(self, flowID, loop=10):
        reclassified_flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            if 'Priority in Map (ACL)' in details['Route']:
                act_priority = details['Route']['Priority in Map (ACL)']
            else:
                act_priority = details['Route']['Priority in Map']

            self.step.genInfo('Excepted priority: %s. Actual priority: %s' % (self.priority1, act_priority))

            if "20000" in act_priority or "20001" in act_priority:
                reclassified_flag = False
                break
            else:
                reclassified_flag = True
                self.step.genInfo('waiting for sleep: 10s and recheck the result.')
                time.sleep(10)
        assert_false(reclassified_flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def test_FlowReclassificationDoesnotWorkWithOverlayBoostLicenseEnabled(self):
        """
        Preconditions:
        1. The appliances are EC-V mode.
        2. Configure labels for interfaces in Deployment page on both appliances  like below:
            lan0 label: Voice       wan0 label: MPLS
            lan1 lable: Data        wan1 label: Internet
        3. Enable subnet sharing.
        Steps:
        1. Add a new overlay in GMS:
            - Select value "Voice" from "Traffic on this LAN Port"
            - Check option "MPLS" for "WAN primary port"
            - Enable "Boost this Traffic"
        2. Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.
        3. Verify Route Policies with priority 20000 are generated automatically.
        4. Generate traffic TCP traffic
        5. Verify flow is matched for the new overlay: The priority of route policy in use should be "20000".
        6. Add a route policy with lower priority '10' on spa and spb.
        7. Verify flow re-classification does not work,so the flow's priority in map still is: '20000'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        resetTunnel(self.spsessions, self.sps)
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.__deleteAllACLPolicies()

