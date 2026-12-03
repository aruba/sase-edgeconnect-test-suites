from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import session
import re
import time
import copy
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp

class SystemVxoaVrfVRRPIPv6Temp(SystemVxoaVRFTemp):
    """
    Steps of this template:
    1.Config VRRP
    2.Verify VRRP Configuration
    3.Verify VRRP State
    4.Modify VRRP Params
    5.Verify VRRP Behavior

    author: Natasha
    """

    # Overload the 'init' method to initialize variables
    def init(self):
        pass

    def before(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        # SPs
        self.sp_names = ['keerthik-ecva', 'keerthik-ecvc']
        self.sps = []

    def configVRRPByRest(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            vrrp_data = []
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                vrrp_tmp = {
                    "pkt_trace": False,
                    "adv_timer": exp_vrrp['adv_timer'],
                    "preempt": exp_vrrp['preempt'],
                    "holddown": 10,
                    "auth": exp_vrrp['auth'],
                    "desc": exp_vrrp['desc'],
                    "enable": exp_vrrp['enable'],
                    "priority": exp_vrrp['priority'],
                    "vipaddr": exp_vrrp['vipaddr'],
                    "interface": exp_vrrp['interface'],
                    "groupId": exp_vrrp['group_id'],
                    "version": exp_vrrp['version'],
                    "mode":"",
                    "master_transitions":"",
                    "masterip":"::",
                    "uptime":"",
                    "vipowner":False,"vmac":""
                }
                vrrp_data.append(vrrp_tmp)
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            if self.vrrp_rest_type == 'gms':
                add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], vrrp_data)
            else:
                add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)


    def verifyVRRPParams(self, exp_cfg={}):
        # verify by reset
        self.verifyVRRPConfigByRest(exp_cfg)
        # verify by cli
        self.verifyVRRPConfig(exp_cfg)


    def verifyVRRPConfigByRest(self, exp_cfg={}):
        self.step.genStep("Expected VRRP configuration as below:")
        self.step.genInfo(exp_cfg)
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Verify VRRP configuration on appliance %s by REST API" % name)
            vrrp_rest = self.getVRRPByRest(sp)
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                for num, act_vrrp in enumerate(vrrp_rest):
                    if int(act_vrrp['groupId']) == int(key):
                        self.step.genInfo('num: %s' % num)
                        self.step.genInfo('exp vrrp: %s' % exp_vrrp)
                        self.step.genInfo('act vrrp: %s' % act_vrrp)
                        assert_equal(str(act_vrrp['interface']), str(exp_vrrp['interface']))
                        assert_equal(str(act_vrrp['enable']).lower(), str(exp_vrrp['enable']).lower())
                        assert_equal(str(act_vrrp['vipaddr']), str(exp_vrrp['vipaddr']))
                        assert_equal(str(act_vrrp['adv_timer']), str(exp_vrrp['adv_timer']))
                        assert_equal(str(act_vrrp['priority']), str(exp_vrrp['priority']))
                        assert_equal(str(act_vrrp['preempt']),  str(exp_vrrp['preempt']))
                        assert_equal(str(act_vrrp['auth']), str(exp_vrrp['auth']))
                        assert_equal(str(act_vrrp['desc']), str(exp_vrrp['desc']))


    def verifyVRRPConfig(self, exp_cfg={}):
        self.step.genStep("Expected VRRP configuration as below:")
        self.step.genInfo(exp_cfg)
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Verify VRRP configuration on appliance %s by CLI" % name)
            self.spsessions[sp].execute("no cli session paging enable", timeout=60)
            ret_show_run = self.spsessions[sp].execute("sh run", timeout=200)
            for key in exp_cfg[str(sp)]:
                exp_vrrp = exp_cfg[str(sp)][str(key)]
                v_if_id = "interface %s vrrp %s" % (exp_vrrp['interface'], exp_vrrp['group_id'])
                v_cli = [
                    '%s ip %s' % (v_if_id, exp_vrrp['vipaddr']),
                    '%s timers advertise %s' % (v_if_id, exp_vrrp['adv_timer']),
                    '%s priority %s' % (v_if_id, exp_vrrp['priority']),
                    '%s %s preempt' % ('no' if not exp_vrrp['preempt'] else '', v_if_id),
                    # '%s authentication %s' % (v_if_id, exp_vrrp['auth']),
                    '%s description %s' % (v_if_id, exp_vrrp['desc']),
                    '%s admin %s' % (v_if_id, exp_vrrp['enable'].lower())
                ]
                list(map(lambda x: assert_true(str(x).strip() in ret_show_run), v_cli))

    def getVRRPByRest(self, sp=0):
        if self.vrrp_rest_type == 'gms':
            get_vrrp = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp])
        else:
            get_vrrp = applianceGetBySp(RestURL.VRRP, self.sps[sp])
        self.step.genInfo(get_vrrp)
        return get_vrrp

    def rebootAppliance(self, sp=0):
        self.step.genStep('Reboot appliance: %s' % self.sp_names[sp])
        self.spsessions[sp].execute('wr m', timeout=60)
        time.sleep(15)
        for num in range(1, 21):
            self.step.genStep("Retry the %d/20 times to reboot appliance in every 30 seconds" % num)
            try:
                ret = self.spsessions[sp].execute('reboot', timeout=60)
                if 'Request failed' not in ret:
                    self.step.genWarning("System shutdown initiated -- logging off.")
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    self.spsessions[sp].execute('exit')
                    break
                else:
                    time.sleep(30)
            except Exception as e:
                self.step.genWarning("System shutdown initiated ... This will take a few minutes ... reboot")
                break
        session.waitForAppliancesToReboot([self.spsessions[sp]], final_wait=240)
        self.step.genStep("Regain appliance [%s] session" % self.sp_names[sp])
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])
        ret_sp_ver = self.spsessions[sp].execute("show version concise")
        self.step.genInfo(ret_sp_ver)

    def configVRRP(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Config VRRP on appliance %s By CLI" % name)
            self.deleteVRRP(sp)
            self.addVRRP(sp, exp_cfg)

    def verifyTestScenarios(self):
        pass

    def waitVRRPToTakeEffect(self, wait_time=30):
        self.step.genStep("Sleep %s seconds to wait VRRP to take into effect." % wait_time)
        time.sleep(wait_time)

    def deleteVRRP(self, sp=0):
        self.step.genStep('Delete all existing VRRP configuration on %s.' % self.sp_names[sp])
        self.spsessions[sp].execute('no cli session paging enable')
        output = self.spsessions[sp].execute('show vrrp brief')
        lines = output.split("\r\n")
        lines_count = len(lines)
        for j in range(lines_count):
            row = lines[j].strip().split()
            if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                self.spsessions[sp].execute('no interface %s vrrp %s' % (row[0], row[1]))
        self.spsessions[sp].execute('wr m')


    def addVRRP(self, sp=0, exp_cfg={}):
        self.step.genStep('Add VRRP by CLI on %s.' % self.sp_names[sp])
        for key in exp_cfg[str(sp)]:
            exp_vrrp = exp_cfg[str(sp)][str(key)]
            v_if_id = "interface %s vrrp %s" % (exp_vrrp['interface'], exp_vrrp['group_id'])
            self.spsessions[sp].execute('%s ip %s' % (v_if_id, exp_vrrp['vipaddr']))
            self.spsessions[sp].execute('%s timers advertise %s' % (v_if_id, exp_vrrp['adv_timer']))
            self.spsessions[sp].execute('%s priority %s' % (v_if_id, exp_vrrp['priority']))
            self.spsessions[sp].execute('%s %s preempt' % ('no' if not exp_vrrp['preempt'] else '', v_if_id))
            self.spsessions[sp].execute('%s authentication %s' % (v_if_id, exp_vrrp['auth']))
            self.spsessions[sp].execute('%s description %s' % (v_if_id, exp_vrrp['desc']))
            self.spsessions[sp].execute('%s admin %s' % (v_if_id, str(exp_vrrp['enable']).lower()))
            self.spsessions[sp].execute('wr m')
            time.sleep(5)

    def SystemVxoaVrfVRRPIPv6Temp(self):
        self.before()
        self.verifyTestScenarios()
        self.waitVRRPToTakeEffect()

    def createBIO_vrf(self, BIOdetail=None,count=1):
        self.step.genStep("Creating overlays")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        bioID = []
        if BIOdetail is None:
            for i in range(1,count+1):
                overlay = "Overlay_Testol0"+"%s" % i
                BIOdetail = {'name': "Testol0"+"%s" % i,
                                  'wanPorts': {"primary": ['1', '2'], "backup": []},
                                  'boostTraffic': True,
                                  'overlayFallbackOption': '1',
                                  'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                                     "localBreakout": {"primary": ["2"], "backup": []}},
                                  'match': {
                                      "overlayAcl": "{\"data\":{\"%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % overlay}}

                ol_id = self.gmsrest.addOverlay(BIOdetail)
                bioID.append(ol_id)
                self.step.genInfo("Overlays created %s" % i)
                self.gmsrest.addApplyOverlays(overlayid=ol_id)
        else:
            for overlay in BIOdetail:
                ol_id = self.gmsrest.addOverlay(overlay)
                #self.step.genInfo("Overlays created %s" % i)
                self.gmsrest.addApplyOverlays(overlayid=ol_id)
                bioID.append(ol_id)
        return bioID

    def restoreVRRP(self, sp=0):
        self.step.genStep('Restore VRRP configurstion for appliance: %s' % self.sp_names[sp])
        # Remove
        self.deleteVRRP(sp)
        # And then restore config
        sp_db_init = self.sps[sp]['init_script'].split('\r\n')
        cmds = [x for x in sp_db_init if 'vrrp' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))
        self.spsessions[sp].execute('wr m')
        time.sleep(30)

    def deleteVRRPByRest(self, exp_cfg={}):
        for sp, name in enumerate(self.sp_names):
            vrrp_data = []
            self.step.genStep("Config VRRP on appliance %s By Rest" % name)
            self.step.genInfo("vrrp_data: %s" % vrrp_data)
            if self.vrrp_rest_type == 'gms':
                add_vrrp = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_VRRP % self.sp_nepk[sp], vrrp_data)
            else:
                add_vrrp = appliancePostBySp(RestURL.VRRP, vrrp_data, self.sps[sp])
            self.step.genInfo(add_vrrp)

    def verifyVRRPDeleteByRest(self, exp_cfg={}):
        self.step.genStep("Expected VRRP configuration as below:")
        self.step.genInfo(exp_cfg)
        for sp, name in enumerate(self.sp_names):
            self.step.genStep("Verify VRRP configuration is deleted")
            vrrp_rest = self.getVRRPByRest(sp)
            assert_equal(vrrp_rest ,[])

    def sendTraffic(self):
        self.step.genStep("Send ping traffic.")
        self.tgs[0]['tgsess'].execute('nohup ping6 %s &' % self.tgs[1]['datapath_ip'])
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgs[0]['tgsess'].execute('killall -9 ping6')
        list(map(lambda x: x.execute("active-flows reset-all"), self.spsessions))

    def verifyFlowEmpty(self,spsession):
        """
        Verify no noisy flows before flow testing.
        :return:
        """
        assert_true(self.verifyFlowsCount(0, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'],spsession))

    def verifyFlowRouting(self, exp_tx_action, exp_wan_routing, exp_lan_routing, exp_priority,sp):
        """
        Verify flow is routed correctly by checking flow details.
        "Priority in Map", "Configured Tx Action", "Tx Action", "WAN routing", "LAN routing"
        :param exp_tx_action:
        :param exp_wan_routing:
        :param exp_lan_routing:
        :param exp_priority:
        :return:
        """
        spsession = ApplianceSession(sp)
        assert_true(self.verifyFlowsCount(1, self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'],spsession))
        old_exp_lan_routing = exp_lan_routing
        old_exp_wan_routing = exp_wan_routing
        if len(exp_lan_routing.split("_")) > 1:
            temp = exp_lan_routing.split("_")
            exp_lan_routing = temp[1] + "," + temp[2]

        if exp_wan_routing:
            # No changes in underlay tunnel and overlay tunnel cases.(sk-vxc1_to_sk-vxa1)
            exp_wan_routing_1=None
            if len(exp_wan_routing.split(" ")) > 1:
                temp = exp_wan_routing.split(" ")
                if self.bridge in exp_wan_routing and self.pass_through in exp_wan_routing:
                    logger.info("Bridge and Passthrough case No Change required")

                # Following pass-through cases are handled in elif condition.
                # pass-through-unshaped (nexthop_<redacted-ip>_lan1)->pass-through-unshaped (<redacted-ip>,lan1)
                # pass-through (nexthop_<redacted-ip>_wan0)->pass-through (<redacted-ip>,wan0)
                elif self.pass_through in temp[0] and len(temp[1].split("_")) > 1:
                    temp1 = temp[1].split("_")
                    exp_wan_routing_1 = temp[0] + " (" + temp1[1] + "," + temp1[2]

                # Following cases are handled in below else condition
                # pt_tunnel_vxc1_<redacted-ip> (nexthop_<redacted-ip>_wan0)->pt_tunnel_vxc1_<redacted-ip>
                # pt_tunnel_vxb1_<redacted-ip> (BRIDGE wan0)->pt_tunnel_vxb1_<redacted-ip>
                # Passthrough_Internet_OTest7 (<redacted-ip>,wan1)-> Passthrough_Internet_OTest7
                else:
                    exp_wan_routing_1 = temp[0]
        for i in range(20):
            flag = False
            details = \
                self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip'], '0', self.sps[0])[
                    'General'][
                    'Route']
            time.sleep(10)
            self.step.genStep("Verify flow is transmitted via tunnel %s." % (exp_tx_action))
            self.step.genInfo("Verify flow details-Priority in Map: Actual: %s, Expected: %s." % (
                details['Priority in Map (ACL)'], exp_priority))
            assert_equal(details['Priority in Map (ACL)'], exp_priority)
            self.step.genInfo("Verify flow details-Configured Tx Action: Actual: %s, Expected: %s." % (
                details['Configured Tx Action'], exp_tx_action))
            assert_equal(details['Configured Tx Action'], exp_tx_action)
            self.step.genInfo(
                "Verify flow details-Tx Action: Actual: %s, Expected: %s." % (details['Tx Action'], exp_tx_action))
            assert_true(details['Tx Action'] in exp_tx_action)
            self.step.genInfo(
                "Verify flow details-WAN routing: Actual: %s, Expected: %s, Old: %s." % (
                details['WAN routing'], exp_wan_routing,old_exp_wan_routing))

            if exp_wan_routing not in re.sub(r'-\w{0,2}\d+\w*', '',
                                             details['WAN routing']) and exp_wan_routing_1 not in re.sub(
                    r'-\w{0,2}\d+\w*', '', details['WAN routing'] if exp_wan_routing_1 else 1):

                time.sleep(5)
                self.step.genInfo("-------loop %s--------" % (i + 1))
                continue
            else:
                flag = True


            self.step.genInfo(
                "Verify flow details-LAN routing: Actual: %s, Expected: %s, Old: %s." % (
                details['LAN routing'], exp_lan_routing, old_exp_lan_routing))
            if exp_lan_routing not in re.sub(r'-\w{0,2}\d+\w*', '', details['LAN routing']):
                time.sleep(5)
                self.step.genInfo("-------loop %s--------" % (i + 1))
                continue
            else:
                flag = True
                break

        assert_true(flag)

    def getFlowDetailRest(self, src_ip, dst_ip, port, sp):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        :param src_ip:
        :param dst_ip:
        :param port:
        :param sp:
        :return:
        """
        self.step.genStep("Get flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        flows = applianceGetBySp(RestURL.FLOWS, sp)['flows']
        self.step.genInfo(flows)
        flow = \
        [x for x in flows if port in [str(x[10]), str(x[17])] and sorted([src_ip, dst_ip]) == sorted([x[9], x[16]])][
            0]
        details = {}
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details


    def verifyFlowsCount(self, expected, src_ip, dst_ip,spsession,loops=10, interval=10, ports=['0']):
        """
        Verify count for flow with specified src/dst ips and port is as expected.
        :param expected:
        :param src_ip:
        :param dst_ip:
        :param loops:
        :param interval:
        :param ports:
        :return:
        """

        self.step.genStep("Verify %s flows are generated(src: %s, dst:%s)." % (expected, src_ip, dst_ip))
        for i in range(loops):
            self.flows = self.fCli.getFlows(spsession, ports)
            self.flows['Flows'] = [x for x in self.flows['Flows'] if
                                   sorted([src_ip, dst_ip]) == sorted([x['ip1'], x['ip2']])]
            if expected == 0 and self.flows['Result'] == False:
                return True
            logging.info("---------Loop %s: %s." % (i + 1, self.flows["Flows"]))
            if len(self.flows["Flows"]) == expected:
                return True
            time.sleep(interval)
        return False

    def shut_interface(self,interface,spsession):
        spsession.execute("interface %s shutdown" % interface)
        spsession.execute("write mem")
        time.sleep(10)

    def unshut_interface(self,interface,spsession):
        spsession.execute("no interface %s shutdown" % interface)
        spsession.execute("write mem")
        time.sleep(10)


    def after(self):
        pass

    def configpingIPSLA(self,json_data,nepk):
        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % nepk, {})
        self.step.genStep("Remove all IPSLA by GMS Response: %s" % ret)

        ret = postGmsRestSession(GmsRestURL.GMS_IPSLA_MANAGER % nepk, json_data)
        self.step.genStep("Create IPSLA by GMS Response: %s" % ret)

    def checkIPSLAStateUp(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status to be Up' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Up':
                self.step.genStep("Oper Status Up ")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Up over 30 times.")


    def checkIPSLAStateDown(self, loop=30):
        for i in range(loop):
            self.step.genStep('Loop [%s]----Verify Oper Status to be Down' % i)
            status = self.getIPTrackingStatus()
            if status['Oper Status'] == 'Down':
                self.step.genStep("Oper Status Down")
                return
            else:
                time.sleep(5)
        assert_true(False, "Status is not Down over 30 times.")

    def checkDownResults(self):
        self.default_prio = 130
        up_prio = self.getVRRPstatus()
        if int(up_prio) == int(self.default_prio) - self.dec_prio:
            self.step.genStep(
                'The default prio is %s, then now the current prip is %s, the prio is descreased to %s.' % (
                self.default_prio, up_prio, self.dec_prio))
            self.step.genStep('Decrease vrrp prio works well.')
        else:
            assert_true(False, "Decrease vrrp prio works failed.")

    def getIPTrackingStatus(self):
        sess = self.spsessions[0]
        response = sess.execute("show ip-tracking manager")
        lines = response.splitlines()
        status = {}
        for line in lines:
            if ":" in line:
                fields_array = line.split(':')
                status[fields_array[0].strip()] = ''.join(fields_array[1:]).strip()
        return status
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.after()

            if self.vrrp_reset == 0:
                self.step.genStep('VRRP reset are skipped')
            else:
                for sp, name in enumerate(self.sp_names):
                    self.restoreVRRP(sp)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
