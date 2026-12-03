import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_pvx100systest4,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_FlowReclassificationWorksWithOverlayBoostLicenseDisabled
]
class TestFlowReclassificationWorksWithOverlayBoostLicenseDisabled(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28672: Verify Boost license disabled on overlay page, flow re-classification works.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.sys_mode = ['bridge', 'router']
        #priority,10,30,5,default,20000
        self.priority1 = self.drive_data['priority'][4]
        self.priority2 = self.drive_data['priority'][0]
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
        self.boostTraffic = 'False'
        deleteTunnel(self.spsessions)
        self.beyond819 = compareApplianceVersion(self.spsessions[0], "8.1.9")
        self.beyond821 = compareApplianceVersion(self.spsessions[0], '8.2.1')
        if self.beyond821:
            self.advertize = ""
        else:
            self.advertize = "advertize enable"
        self.drive_data['wan_labels'][0] = "MPLS"

    def __AddSubnetForSystest4OnSpb(self):
        self.step.genStep("Add subnet(tgb.eth1) for systest4 On SPB")
        tg_subnet = re.findall(r'.*\.', self.tb_para["TG2_DPIP"])[0] + '0/24'
        self.spsessions[1].execute('subnet %s %s' % (tg_subnet, self.advertize))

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
                "boostTraffic": False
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
        assert_true('%s' % ol in result)

    def configRoutePolicies(self, protocol,destination,priority):
        pass

    def verifyFlowsBeforeReclassfication(self,loop=5):
        periodValue=int(self.periodValue)
        self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        time.sleep(periodValue)
        flag = False
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify flow is matched with the new overlay. Check the priority of route policy in use should be %s' % ((i),self.priority1))
            details = self.getFlowDetailRest(val= self.port[0])
            if 'Priority in Map (ACL)' in details['General']['Route']:
                act_priority = details['General']['Route']['Priority in Map (ACL)']
                self.priority1 = self.drive_data['priority'][9]
            else:
                act_priority = details['General']['Route']['Priority in Map']
                self.priority1 = self.drive_data['priority'][4]

            if "Optimization" in list(details['General'].keys()):
                details_opt = details['General']['Optimization']
            if "Optimization" in list(details.keys()):
                details_opt = details['Optimization']['Optimization']

            self.step.genInfo('Excepted Route policy priority: %s,Optimization is \'No\'. Actual Route policy priority: %s,Optimization is %s' %(self.priority1, act_priority, details_opt['TCP Acceleration Status']))
            if act_priority in ['20001 (ACL: 10)', '20000 (ACL: 10)', '20000'] and details_opt['TCP Acceleration Status'] == 'No':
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
        periodValue=int(self.periodValue)

        # bug:VXOA-47655:Auto Flow Reclassification doesn't work, but manual works
        # In current design, the flow is "Internet Bound", then won't auto-reclassify.
        # but if manually reclassify flow ,the flow will be forced to change

        #self.step.genInfo('waiting for sleep: %ss and then check the result' % periodValue)
        #time.sleep(periodValue)

        self.step.genStep("Wait for flow reclassify to happen")
        appliancePost(RestURL.FLOW_RECLASSIFICATION, {"spIds": []})
        time.sleep(3)

        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            #if self.beyond819:
             #   act_priority = details['Route']['Priority in Map (ACL)']
              #  self.priority2 = self.drive_data['priority'][5]
            #else:
            act_priority = details['Route']['Priority in Map']
            self.priority2 = self.drive_data['priority'][0]
            self.step.genInfo('Excepted priority: %s. Actual priority: %s' %(self.priority2, act_priority))
            if self.priority2 == act_priority:
                flag = True
                break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        assert_equal(flowID, details['Stats']['Flow ID'])

    def test_FlowReclassificationWorksWithOverlayBoostLicenseDisabled(self):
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
            - Disable "Boost this Traffic"
        2. Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.
        3. Verify Route Policies with priority 20000 are generated automatically.
        4. Generate traffic TCP traffic
        5. Verify flow is matched for the new overlay: The priority of route policy in use should be "20000".
        6. Add a route policy with lower priority '10' on spa and spb.
        7. Verify the flow's priority in map after Flows Reclassification is: '10'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        resetTunnel(self.spsessions, self.sps)
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        self.__deleteAllACLPolicies()