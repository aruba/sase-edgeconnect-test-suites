import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_overlay_settings_changed_multiple_times
]
class TestFlowReclassificationWorksWithOverlaySettingsChangedMultipleTimes(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28270: OverlayManagerReclassification-Change overlay settings multiple times when a flow is active, verify auto flow re-classification works.
    author: yye
    """
    # 'init' method to initialize variable
    def init(self):
        #priority,10,30,5,default,20000
        if compareApplianceVersion(self.spsessions[0],"8.3.0"):
            self.priority1 = self.drive_data['priority'][8]
            self.priority4 = self.drive_data['priority'][4]
            self.priority2 = self.drive_data['priority'][4]
        elif compareApplianceVersion(self.spsessions[0],"8.2.0"):
            self.priority1 = self.drive_data['priority'][8]
            self.priority4 = self.drive_data['priority'][4]
            self.priority2 = self.drive_data['priority'][4]
        else:
            self.priority1 = self.drive_data['priority'][4]
            self.priority2 = self.drive_data['priority'][3]
            self.priority4 = self.drive_data['priority'][3]

        if compareApplianceVersion(self.spsessions[0],"8.3.0"):
            self.priority3 = self.drive_data['priority'][9]
        else:
            self.priority3 = self.drive_data['priority'][7]

        #protocol,tcp,udp,icmp
        self.protocol = self.drive_data['protocol'][1]
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.ol = genRandomChar("alphabet", 8)
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.update = 1
        self.acl_name = genRandomChar("alphabet", 8)
        self.overlay_flag = 'yes'
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
        deleteTunnel(self.spsessions)
        self.sp_version = getApplianceVersion(self.spsessions[0], "first_3d_int")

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

    def before(self):
        self.step.genStep("Add a new overlay '%s' with \"Traffic on this LAN Port: Voice,Overlay Down Action: Pass Through,Traffic Class: 1\" and apply it to appliances." % self.ol)
        data = {"name": self.ol, "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]},"overlayFallbackOption": "1" ,"trafficClass": "1","wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]],"backup": []},
                "internetPolicy": {
                    "policyList": [
                        "backhaul_via_overlay"
                    ]}
                }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genInfo("Verify overlay(count:1)/underlay(count:1) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=2)

        self.step.genInfo("Verify route policy with priority %s,QoS policy with priority %s, Fallback value set as Pass Through are applied by overlay." % (self.priority1,self.priority1))
        result=self.spsessions[0].execute("show route-map map1 %s" % self.priority1)
        assert_true('%s overlay' % self.ol in result)
        result=self.spsessions[0].execute("show qos-map map1 %s" % self.priority1)
        assert_true('%s overlay' % self.ol in result)

        self.step.genInfo("Get overlay tunnel id.")
        hostname = self.sps[1]['name'].upper()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        if self.tb_para['testbed_type'] == "hardware":
            hostname = self.sps[1]['name']

        self.ol_tunnel = "to_%s_%s" % (hostname, self.ol)
        pri_udl_tunnel = "to_%s_%s-%s" % (hostname, self.drive_data['wan_labels'][0], self.drive_data['wan_labels'][0])
        result = self.spsessions[0].execute("show tunnel %s" % self.ol_tunnel)
        self.ol_tunnel_id = re.findall(r'%s\((.*?)\)' % self.ol_tunnel, result)[0]
        self.pri_udl_tunnel_id = re.findall(r'%s\((.*?)\)' % pri_udl_tunnel, result)[0]

    def configRoutePolicies(self, protocol,destination,priority):
        pass

    def verifyFlowsBeforeReclassfication(self,loop=5):
        flag = False
        for i in range(loop):
            self.step.genInfo('Loop [%s]----Verify flow is matched with the new overlay. Check the priority of route policy in use should be %s,the priority of QoS policy in use should be %s,the traffic class should be 1 and the outbound tunnel should be overlay tunnel %s or %s' % ((i),self.priority1,self.priority1,self.ol_tunnel_id,self.ol_tunnel))
            details = self.getFlowDetailRest(val= self.port[0])['General']
            if self.sp_version>=820:
                self.step.genInfo('Excepted Route policy priority: %s, QoS policy priority: %s,QoS-traffic class:1, Outbound Tunnel is ovarlay tunnel: %s or %s.'
                              'Actual Route policy priority: %s,QoS policy priority: %s,QoS-traffic class: %s,outbound Tunnel: %s'
                              %(self.priority1,self.priority4,self.ol_tunnel_id,self.ol_tunnel,details['Route']['Priority in Map'],details['QoS']['Priority in Map'],details['QoS']['Traffic Class Configured'],details['Route']['Tx Action']))
                if self.priority1 == details['Route']['Priority in Map'] and self.priority4 == details['QoS']['Priority in Map'] and details['QoS']['Traffic Class Configured'] == '1' and details['Route']['Tx Action'] in (self.ol_tunnel_id, self.ol_tunnel):
                    flag=True
                    break

            elif (self.sp_version > 814 and self.sp_version<820) or self.sp_version == 0:
                self.step.genInfo('Excepted Route policy priority: %s, QoS policy priority: %s,QoS-traffic class:1, Outbound Tunnel is ovarlay tunnel: %s or %s.'
                              'Actual Route policy priority: %s,QoS policy priority: %s,QoS-traffic class: %s,outbound Tunnel: %s'
                              %(self.priority1,self.priority1,self.ol_tunnel_id,self.ol_tunnel,details['Route']['Priority in Map'],details['QoS']['Priority in Map'],details['QoS']['Traffic Class Configured'],details['Route']['Tx Action']))
                if self.priority1 == details['Route']['Priority in Map'] and self.priority1 == details['QoS']['Priority in Map'] and details['QoS']['Traffic Class Configured'] == '1' and details['Route']['Tx Action'] in (self.ol_tunnel_id, self.ol_tunnel):
                    flag=True
                    break
            else:
                self.step.genInfo('Excepted Route policy priority: %s, QoS policy priority: %s,QoS-traffic class:1, Outbound Tunnel is ovarlay tunnel: %s or %s.'
                              'Actual Route policy priority: %s,QoS policy priority: %s,QoS-traffic class: %s,outbound Tunnel: %s'
                              %(self.priority1,self.priority1,self.ol_tunnel_id,self.ol_tunnel,details['Route']['Priority in Map'],details['QoS']['Priority in Map'],details['QoS']['Traffic Class'],details['Route']['Tx Action']))
                if self.priority1 == details['Route']['Priority in Map'] and self.priority1 == details['QoS']['Priority in Map'] and details['QoS']['Traffic Class'] == '1' and details['Route']['Tx Action'] in (self.ol_tunnel_id,self.ol_tunnel):
                    flag=True
                    break
            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        self.step.genInfo('The Flow ID is %s' % details['Stats']['Flow ID'])
        return details['Stats']['Flow ID']

    def updateRoutePolicies(self):
        if self.update == 1:
            self.step.genStep("Change Traffic Access Policy:Match Traffic from 'Voice' to 'Data'" )
            data = {"match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][1]]}}
        if self.update == 2:
            self.step.genStep("Add a new ACL(rule) on both appliances, set permit matchstr protocol:udp and then change Traffic Access Policy to use the ACL on GMS" )
            self.__configACLPolicy()
            self.step.genStep("Change Traffic Access Policy to use ACL on GMS")
            data = {"match": {"acl": self.acl_name}}
        if self.update == 3:
            self.step.genStep("Change shaping traffic class from '1' to '2'" )
            data = {"trafficClass": "2"}
        if self.update == 4:
            self.step.genStep("Change down action from 'pass-through' to 'drop' and admin down the primary underlay tunnel:interface tunnel admin down" )
            data = {"overlayFallbackOption": "3"}
        self.step.genInfo('update overlay data is %s' % data)
        self.gmsrest.updateOverlay(self.ol_id, data)
        self.step.genInfo('waiting for sleep: 10s')
        time.sleep(10)

    def verifyFlowsReclassficationWorks(self, flowID, loop=15):
        flag = False
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Flows' % (i))
            details = self.getFlowDetailRest(val=self.port[0])
            details=details['General']
            if compareApplianceVersion(self.spsessions[0], "8.2.0"):
                if self.update == 1:
                    self.step.genInfo('Excepted Route policy priority: %s. Actual Route policy priority: %s' % (self.priority2, details['Route']['Priority in Map']))
                    if details['Route']['Priority in Map'] == self.priority1:
                        flag = True
                        break
                elif self.update == 2:
                    if 'Priority in Map (ACL)' in list(details['Route'].keys()):
                        self.step.genInfo('Excepted Route policy priority: %s. Actual Route policy priority: %s' % (self.priority3, details['Route']['Priority in Map (ACL)']))
                        if details['Route']['Priority in Map (ACL)'] == self.priority3:
                            flag = True
                            break
                    else:
                        self.step.genInfo('Excepted Route policy priority: %s. Actual Route policy priority: %s' % (self.priority2, details['Route']['Priority in Map']))
                        if details['Route']['Priority in Map'] == self.priority2:
                            flag = True
                            break

                elif self.update == 3:
                    if self.sp_version > 814 or self.sp_version == 0:
                        if 'Priority in Map (ACL)' in list(details['QoS'].keys()):
                            self.step.genInfo('Excepted QoS policy priority: %s, traffic class: 2. Actual QoS policy priority: %s,traffic class: %s' % (self.priority3, details['QoS']['Priority in Map (ACL)'],details['QoS']['Traffic Class Configured']))
                            if details['QoS']['Priority in Map (ACL)'] == self.priority3 and details['QoS']['Traffic Class Configured'] == "1":
                                flag = True
                                break
                        else:
                            self.step.genInfo('Excepted QoS policy priority: %s, traffic class: 2. Actual QoS policy priority: %s,traffic class: %s' % (self.priority4, details['QoS']['Priority in Map'],details['QoS']['Traffic Class Configured']))
                            if details['QoS']['Priority in Map'] == self.priority4 and details['QoS']['Traffic Class Configured'] == "2":
                                flag = True
                                break

                    else:
                        self.step.genInfo('Excepted QoS policy priority: %s, traffic class: 2. Actual QoS policy priority: %s,traffic class: %s' % (self.priority1, details['QoS']['Priority in Map'], details['QoS']['Traffic Class']))
                        if details['QoS']['Priority in Map'] == self.priority1 and details['QoS']['Traffic Class'] == "2":
                            flag = True
                            break
                elif self.update == 4:
                    self.step.genInfo('Admin down overlay tunnel(primary underlay tunnel). %s' % self.pri_udl_tunnel_id)
                    self.spsessions[0].execute("interface tunnel %s admin down" % self.pri_udl_tunnel_id)
                    self.verifyTunnelsUpCount(self.spsessions, max_tun=0)
                    if 'Priority in Map (ACL)' in list(details['Route'].keys()):
                        self.step.genInfo('Excepted Route policy priority: %s, Outbound Tunnel: Policy drop. Actual Route policy priority: %s,Outbound Tunnel: %s' % (self.priority3, details['Route']['Priority in Map (ACL)'],details['Route']['Tx Action']))
                        if self.priority3 == details['Route']['Priority in Map (ACL)'] and details['Route']['Tx Action'] == "Policy drop":
                            flag = True
                            break
                    else:
                        self.step.genInfo('Excepted Route policy priority: %s, Outbound Tunnel: Policy drop. Actual Route policy priority: %s,Outbound Tunnel: %s' % (
                                self.priority2,details['Route']['Priority in Map'], details['Route']['Tx Action']))
                        if self.priority2 == details['Route']['Priority in Map'] and details['Route']['Tx Action'] =="Policy drop":
                            flag = True
                            break

            else:
                if self.update == 1:
                    self.step.genInfo('Excepted Route policy priority: %s. Actual Route policy priority: %s' % (
                        self.priority2, details['Route']['Priority in Map']))
                    if details['Route']['Priority in Map'] == self.priority2:
                        flag = True
                        break
                elif self.update == 2:
                    if 'Priority in Map (ACL)' in list(details['Route'].keys()):
                        self.step.genInfo('Excepted Route policy priority: %s. Actual Route policy priority: %s' % (
                            self.priority3, details['Route']['Priority in Map (ACL)']))
                        if details['Route']['Priority in Map (ACL)'] == self.priority3:
                            flag = True
                            break
                    else:
                        self.step.genInfo('Excepted Route policy priority: %s. Actual Route policy priority: %s' % (
                            self.priority1, details['Route']['Priority in Map']))
                        if details['Route']['Priority in Map'] == self.priority1:
                            flag = True
                            break


                elif self.update == 3:
                    if self.sp_version > 814 or self.sp_version == 0:
                        if 'Priority in Map (ACL)' in list(details['QoS'].keys()):
                            self.step.genInfo(
                                'Excepted QoS policy priority: %s, traffic class: 2. Actual QoS policy priority: %s,traffic class: %s' % (
                                    self.priority3, details['QoS']['Priority in Map (ACL)'],
                                    details['QoS']['Traffic Class Configured']))
                            if details['QoS']['Priority in Map (ACL)'] == self.priority3 and details['QoS'][
                                'Traffic Class Configured'] == "1":
                                flag = True
                                break
                        else:
                            self.step.genInfo(
                                'Excepted QoS policy priority: %s, traffic class: 2. Actual QoS policy priority: %s,traffic class: %s' % (
                                    self.priority1, details['QoS']['Priority in Map'],
                                    details['QoS']['Traffic Class Configured']))
                            if details['QoS']['Priority in Map'] == self.priority1 and details['QoS'][
                                'Traffic Class Configured'] == "2":
                                flag = True
                                break

                    else:
                        self.step.genInfo(
                            'Excepted QoS policy priority: %s, traffic class: 2. Actual QoS policy priority: %s,traffic class: %s' % (
                                self.priority1, details['QoS']['Priority in Map'], details['QoS']['Traffic Class']))
                        if details['QoS']['Priority in Map'] == self.priority1 and details['QoS'][
                            'Traffic Class'] == "2":
                            flag = True
                            break
                elif self.update == 4:
                    self.step.genInfo('Admin down overlay tunnel(primary underlay tunnel). %s' % self.pri_udl_tunnel_id)
                    self.spsessions[0].execute("interface tunnel %s admin down" % self.pri_udl_tunnel_id)
                    self.verifyTunnelsUpCount(self.spsessions, max_tun=0)
                    if 'Priority in Map (ACL)' in list(details['Route'].keys()):
                        self.step.genInfo(
                            'Excepted Route policy priority: %s, Outbound Tunnel: Policy drop. Actual Route policy priority: %s,Outbound Tunnel: %s' % (
                                self.priority3, details['Route']['Priority in Map (ACL)'],details['Route']['Tx Action']))
                        if self.priority3 == details['Route']['Priority in Map (ACL)'] and details['Route']['Tx Action'] == "Policy drop":
                            flag = True
                            break
                    else:
                        self.step.genInfo(
                            'Excepted Route policy priority: %s, Outbound Tunnel: Policy drop. Actual Route policy priority: %s,Outbound Tunnel: %s' % (
                                self.priority1, details['Route']['Priority in Map'], details['Route']['Tx Action']))
                        if self.priority1 == details['Route']['Priority in Map'] and details['Route']['Tx Action'] == "Policy drop":
                            flag = True
                            break


            self.step.genInfo('waiting for sleep: 10s')
            time.sleep(10)
        assert_true(flag)
        assert_equal(flowID,details['Stats']['Flow ID'])

    def after(self):
        self.update=2
        self.updateRoutePolicies()
        self.verifyFlowsReclassficationWorks(self.flowID)


    def test_FlowReclassificationWorksWithOverlaySettingsChangedMultipleTimes(self):
        """
        Preconditions:
        1. Configure lables for interfaces in Deployment page on both appliances  like below:
            lan0 label: Voice       wan0 label: MPLS
            lan1 lable: Data        wan1 label: Internet
        Steps:
        1. Add a new overlay in GMS:
            - Select value "Voice" from "Traffic on this LAN Port"
            - Check option "MPLS" for "WAN primary port"
            - Check option "Internet" for "WAN backup port"
            - Select value "Pass Through" for "Overlay Down Action"
        2. Apply this overlay to both appliances, wait for a few seconds for overlay settings ready.
        3. Verify route policy with priority 20000 is created by overlay and its Fallback value is "pass-through".
        4. Generate traffic(Non TCP accelerated flows): UDP
            tga->tgb tga.eth0(which connects Voice interface)
        5. Verify flow is matched for the new overlay.
            - Check the details of this flow via rest url, the priority of Route policy in use should be "20000" and the outbound tunnel should be overlay tunnel(e.g. bondedTunnel_1).
        6. Admin down the primary underlay tunnel: interface tunnel tunnel_1 admin down
        7. Verify the priority of route policy in use after Flows Reclassification should be '20000' and Outbound tunnel should be the tunnel which set for 'Overlay Down Action':pass-through
        8. Change down action from 'pass-through' to 'drop'.
        9. Verify the priority of route policy in use after Flows Reclassification should be '20000' and Outbound tunnel should be the tunnel which set for 'Overlay Down Action':Policy drop
        """
        self.systemVxoaAutoFlowReclassificationTemp()

    def tearDown_Case(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        resetTunnel(self.spsessions, self.sps)
        self.__deleteAllACLPolicies()
