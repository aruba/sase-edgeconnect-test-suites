import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import os
import sys

class SystemVxoaPortFlexibilityTemp(object):
    """
    Steps of this template:
    1. Switch appliance to the target system mode
    2. Verify reboot is required on appliance
    3. Reboot appliance
    4. Verify appliance switches to the target system mode after reboot is done
    5. Configre network on TG if necessary
    6. Create tunnel between appliances
    7. Verify tunnel becomes up-active
    8. Run Script using TCP, ICMP, and UDP traffic for pass-through, pass-through-unshaped, drop, tunnel.
    author: yizhang
    """
    #Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = None
        self.spb = None
    
    #Overload the 'init' method to initialize variable
    def init(self):
        self.target_mode = None
        self.wanIPs = [[]]
        self.tgdpIPs = [[]]
    
    #Overload the 'getOrigModeConfig' method to get initial config commands for system mode
    def getOrigModeConfig(self):
        pass
    
    #Overlay the 'before' method to do some pre-setup
    def before(self):
        pass
    
    #Overload the 'switchMode' method to switch to the target system mode
    def switchMode(self):
        pass
        
    #Overload the 'configTgNetwork' method to configure network settings on TG
    def configTgNetwork(self):
        pass
    
    #Overload the 'configTgNetwork' method to restore network settings on TG
    def restoreTgNetwork(self):
        pass
    
    #Overload the 'changeVmNic' method to change network lable on vm
    # - used in convertion between server and other modes
    def changeVmNic(self, enable_server_mgmt0=True):
        self.step.genStep("Login host via vsphere client.")
        self.vmInst.vSphereLogin()
        vm_name = self.drive_data['vm_name'][0]
        # "wan0-vxa" is for server mode mgmt0
        # "VM Network" is for bridge/router/inline-router mode mgmt0
        network_name = self.drive_data['vm_network_label'][0] if enable_server_mgmt0 else self.drive_data['vm_network_label'][1]
        self.step.genStep("On vsphere client, configure vm '%s' mgmt0 network label to '%s'." % (vm_name, network_name))
        self.vmInst.changeVmNic(vm_name, network_name)
        self.step.genInfo("Sleep 70 seconds.")
        time.sleep(70)
        self.step.genStep("Disconnect vSphere host.")
        self.vmInst.disconnectHost()
    
    #Overload the 'configVmNetwork' method to config network on vm
    def configVmNetwork(self):
        self.changeVmNic(False)
    
    #Overload the 'restoreVmNetwork' method to restore network on vm
    def restoreVmNetwork(self):
        self.changeVmNic(True)
    
    #Overload the 'reboot' method to reboot
    # - In some cases, such as convertion from server to bridge, mgmt ip will be changed,
    #   so 'waitForAppliancesToReboot' will not take effect.
    def reboot(self):
        self.step.genStep("Reboot appliance.")
        response = self.spsessions[0].execute("reboot")
        if "save first" in response:
            self.spsessions[0].execute("yes")
        time.sleep(15)
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        self.step.genInfo("Sleep 50 seconds.")
        time.sleep(50)
    
    #Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass

    def changeToServer(self):
        self.spsession = ApplianceSession(self.sps[0])
        sys_info = getSystemInfo(self.spsession)
        if sys_info['System Mode'] != "server" or (lab_credentials.get('ip_0971')) not in sys_info['IP Address']:
            self.spsession.execute("no system mode")
            self.spsession.execute("no system routing inline")
            self.spsession.execute("system mode server", timeout=100)
            self.spsession.execute("wr m", timeout=100)
            self.spsession.execute("reboot noconfirm")
            self.spsession.close()
            self.restoreVmNetwork()
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.init_sps()
        self.spsessions = [None, None]
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa)), dict(ApMgmGlobals.getApplianceByIndex(self.spb))]
        # CLI Sessions for both appliances
        self.vmInst = VmWareTools(self.drive_data['vm_host'][0], self.drive_data['vm_host'][1],
                                  self.drive_data['vm_host'][2], self.drive_data['vm_host'][3])

        for i, sp in enumerate(self.sps):
            if self.sps[i]['name'] == "auto-vxa":
                try:
                    self.spsessions[i] = ApplianceSession(sp)
                except:
                    try:
                        self.step.genStep("SSH to %s failed, tried to change it to server" % self.sps[i]['name'])
                        old_ip = self.sps[i]['mgmt_addr']
                        self.sps[0]['mgmt_addr'] = str(self.drive_data['new_mgmtip'][0])
                        self.changeToServer()
                        time.sleep(90)
                        self.sps[i]['mgmt_addr'] = old_ip
                        self.spsessions[i] = ApplianceSession(sp)
                    except:
                        self.step.genStep("Change to server failed, tried to reboot %s" % self.sps[i]['name'])
                        self.vmInst.vSphereLogin()
                        self.vmInst.vSpherePower(self.drive_data['vm_name'][0], on=0)
                        time.sleep(20)
                        self.vmInst.vSpherePower(self.drive_data['vm_name'][0], on=1)
                        time.sleep(120)
                        self.sps[i]['mgmt_addr'] = old_ip
                        self.changeToServer()
                        self.spsessions[i] = ApplianceSession(sp)
                self.changeToServer()
                for count in range(5):
                    try:
                        self.spsessions[i] = ApplianceSession(sp)
                        break
                    except Exception as e:
                        time.sleep(60)
            else:
                self.spsessions[i] = ApplianceSession(sp)
        if not hasattr(self, 'tgs_info'):
            self.tgs_info = createAllTgInfos()
        alphabets = string.ascii_letters
        self.tgs = [self.tgs_info[alphabets.index(self.spa)], self.tgs_info[alphabets.index(self.spb)]]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.port = self.drive_data['port']
        self.prots = self.drive_data['protocols']
        self.dests = self.drive_data['destinations']
        self.beyond817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        self.flow_dests = self.drive_data['flow_destinations']
        self.reboot_required = True if self.beyond817 else False
        self.flow_test_required = True
        self.pingTraffic = True if os.getenv("PINGTRAFFIC") == 'TRUE' else False
        self.bonding_enabled = False
        # Verify ip table when target mode is dual/tri inline router
        self.verify_ip_table = False
        # Switch from server to other modes, should configure network label on vm mgmt0 by invoking vmware APIs
        self.vm_config_required = False
        self.skip_errors = True
        self.init()
        
    def systemVxoaPortFlexibilityTemp(self):
        self.step.genStep("Get original mode configuration commands.")
        self.cmds = self.getOrigModeConfig()
        self.step.genInfo("Original mode configuration commands: %s." % self.cmds)
        
        self.before()
        
        # Switch appliance from current mode to target mode
        self.switchMode()
        
        self.step.genStep("Verify reboot is required or not: %s." % self.reboot_required)
        response = self.spsessions[0].execute("show system")
        assert_equal("REBOOT REQUIRED" in response, self.reboot_required)
        
        if self.reboot_required:
            self.reboot()
            if self.vm_config_required:
                self.configVmNetwork()
            else:
                time.sleep(90)
            self.spsessions[0] = ApplianceSession(self.sps[0])
        
        self.step.genStep("Verify appliance switches to %s mode." % self.target_mode)
        self.step.genStep("Verify bonding is enabled: %s." % self.bonding_enabled)
        sys_info = getSystemInfo(self.spsessions[0])
        assert_equal(self.target_mode, sys_info['System Mode'])
        assert_equal('yes' if self.bonding_enabled else 'no', sys_info['Bonding Enabled'])
        
        # Verify the passthrough route tables when you are testing with dual inline router mode and above. 
        # Verify the WAN0 has the lowest metric for WAN Egress traffic.
        # Enter the commands below to see the route table 400 from shell when you are first in the CLI
        # en
        # _spsshell
        # ip route show table 400
        # From vxoa 8.1.7, no longer need to enter "ip route table show 400" since this routing table has been 
        # combined with both all WAN and LAN data-path routes. You can now enter "sh subnet dump" via the CLI
        if self.verify_ip_table:
            self.step.genStep("Verify the passthrough route tables when testing with dual inline router mode and above.")
            self.step.genStep("Verify the WAN0 has the lowest metric for WAN Egress traffic.")
            if self.beyond817:
                response = self.spsessions[0].execute("sh subnet dump")
            else:
                applianceCliToShell(self.spsessions[0])
                response = self.spsessions[0].execute("ip route show table 400")
                applianceShellToCli(self.spsessions[0])
            pri = 10000
            interface = None
            for line in response.splitlines():
                if line.startswith("default"):
                    act_pri = int(re.findall(r'metric.*?(\d+)', line)[0])
                    if act_pri < pri:
                        pri = int(act_pri)
                        interface = re.findall(r'dev\s+([\d\w]+)', line)[0]
            assert_equal(interface, 'wan0', "The interface with the lowest metric is %s." % interface)
            
        
        # Configure network on TG if necessary
        self.configTgNetwork()
        
        if self.flow_test_required:
            self.step.genStep("Create tunnel between appliances.")
            deleteTunnel(self.spsessions)
            self.tunnels = []
            for i, wanIP in enumerate(self.wanIPs):
                tunnel_a = "%s_to_%s_%s" % (self.sps[0]['name'], self.sps[1]['name'], i)
                tunnel_b = "%s_to_%s_%s" % (self.sps[1]['name'], self.sps[0]['name'], i)
                self.tunnels.append([tunnel_a, tunnel_b])
                self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_a, wanIP[0], wanIP[1]))
                self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)
                self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto udp" % (tunnel_b, wanIP[1], wanIP[0]))
                self.spsessions[1].execute("interface tunnel %s admin up" % tunnel_b)
        
            self.step.genStep("Verify tunnel(s) is up.")
            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel[0]))
        
            #self.step.genInfo("Sleep 15 seconds.")
            #time.sleep(15)
        
            # Run Script using TCP, ICMP, and UDP traffic for pass-through, pass-through-unshaped, drop, tunnel.
            self.__startFlowsTesting()
        
        self.after()
        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            # Abort traffic and restore network configuration on TG
            if self.flow_test_required:
                self.abortFlows()
            self.restoreTgNetwork()
            clearAllTgInfos(self.tgs_info)
            
            # Restore route policy, tunnel, system mode
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            if self.reboot_required:
                self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            # Restore vm configuration
            if self.vm_config_required:
                self.restoreVmNetwork()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
            
    def verifyFlowsCount(self, spsession, expected, ports, srcIP, dstIP, protocol=None, dest=None, loops=15, interval=10):
        for i in range(loops):
            self.flows = self.fCli.getFlows(spsession, ports)
            if expected == 0 and self.flows['Result'] == False:
                return True
            if protocol != None and dest != None:
                self.flows['Flows'] = [x for x in self.flows['Flows'] if sorted([x['ip1'], x['ip2']])==sorted([srcIP, dstIP]) and x['protocol'] in protocol and x['tunnel']==dest]
            else:
                self.flows['Flows'] = [x for x in self.flows['Flows'] if sorted([x['ip1'], x['ip2']])==sorted([srcIP, dstIP])]
            logging.info("---------Loop %s: %s." % (i+1,self.flows["Flows"]))
            if len(self.flows["Flows"]) == expected:
                return True
            time.sleep(interval)
        return False

    def abortFlows(self):
        abortSendTrafficsByIperf(self.tgs[1], self.tgs[0])
        pingAbort(self.tgs[0])
        # Reset flows
        flows = [x for x in applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows'] if sorted([self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']]) == sorted([x[9], x[16]])]
        flows_id = [int(x[0]) for x in flows]
        self.step.genInfo("Reset flows: %s." % flows)
        appliancePostBySp(RestURL.FLOW_RESET, {"spIds":flows_id}, self.sps[0])
        try:
            self.spsessions[0].execute("show version concise")
        except:
            self.spsessions[0].close()
            self.spsessions[0] = ApplianceSession(self.sps[0])
    
    def __startFlowsTesting(self):
        for tunnel in self.tunnels:
            self.dests = self.dests + ["tunnel " + tunnel[0]]
            self.flow_dests = self.flow_dests + [tunnel[0]]
        
        for tgdpIP in self.tgdpIPs:
            self.tgs[0] = [x for x in self.tgs_info if x['datapath_ip'] == tgdpIP[0]][0]
            self.tgs[1] = [x for x in self.tgs_info if x['datapath_ip'] == tgdpIP[1]][0]
            
            # Print interface configuration and IP table of TGs
            self.step.genStep("Print eth1 configuration and IP table of TGs.")
            for tg in self.tgs:
                self.step.genInfo("TG: %s" % tg['name'])
                self.step.genInfo("TG eth1 config: %s" % tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth1"))
                self.step.genInfo("TG IP table: %s" % tg['tgsess'].execute("ip route"))
            
            for i,dest in enumerate(self.dests):
                # Configure route policy with following destinations:
                # pass-through shaped, pass-through unshaped, drop, tunnel(s)
                
                # Send tcp, icmp, udp traffic with specific destination
                self.step.genStep("Configure router policy, set destination to %s. Send tcp, udp, icmp traffic." % dest)
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgs[0]['datapath_ip'], self.tgs[1]['datapath_ip']))
                self.spsessions[0].execute("route-map map1 10 set %s" % dest)
                self.spsessions[0].execute("route-map map1 20 match matchstr src_ip:%s/32,dst_ip:%s/32" % (self.tgs[1]['datapath_ip'], self.tgs[0]['datapath_ip']))
                self.spsessions[0].execute("route-map map1 20 set %s" % dest)
                time.sleep(30)
                if self.pingTraffic == True:
                    # ICMP traffic, port:0
                    pinging(self.tgs[0], self.tgs[1])
                    time.sleep(10)
                    self.step.genStep("Verify detail is correct for %s flow via %s." % (str(self.prots), dest))
                    assert_true(self.verifyFlowsCount(self.spsessions[0], 1, self.port, tgdpIP[0], tgdpIP[1], self.prots, self.flow_dests[i]))
                else:
                    # TCP traffic, port:2011
                    sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.port[0]], protocol=self.prots[0], bw='1k')
                    # UDP traffic, port:2012
                    sendTrafficsOnPortsByIperf(self.tgs[1], self.tgs[0], [self.port[1]], protocol=self.prots[1], bw='1k')
                    # ICMP traffic, port:0
                    pinging(self.tgs[0], self.tgs[1])
                
                    #self.step.genInfo("Sleep 10 seconds.")
                    #time.sleep(10)

                    # Verify the traffic could run via the destination
                    self.step.genStep("Verify detail is correct for %s flow via %s." % (str(self.prots), dest))
                    assert_true(self.verifyFlowsCount(self.spsessions[0], 3, self.port, tgdpIP[0], tgdpIP[1], self.prots, self.flow_dests[i]))

                for i in range(20):
                    self.step.genInfo("Abort flow.")
                    self.abortFlows()
                    self.step.genInfo("Verify no flow exist.")
                    flag = self.verifyFlowsCount(self.spsessions[0], 0, self.port, tgdpIP[0], tgdpIP[1], loops=2)
                    if flag:
                        break
                    else:
                        time.sleep(2)
                assert_true(flag)

    def configureRouteMode(self, spsession, ips, nexthops, interfaces):
        self.spsessions[0].execute("no cli default auto-logout")
        if self.beyond817:
            for i in range(8):
                self.spsessions[0].execute("no system router rtr%d" % (i + 1))
            for i in range(len(ips)):
                self.spsessions[0].execute("system router rtr%d create interface %s both" % (i+1, interfaces[i]))

            self.spsessions[0].execute("wr m", timeout=60)
            self.spsessions[0].execute("reboot noconfirm", timeout=60)
            session.waitForAppliancesToReboot([self.spsessions[0]])
            self.spsessions[0].close()
            time.sleep(50)
            self.spsessions[0] = ApplianceSession(self.sps[0])
            for i in range(len(ips)):
                self.spsessions[0].execute("system router rtr%d ip %s /24 nexthop %s vlan 0" % (i+1, ips[i], nexthops[i]))
                #spsession.execute("system router rtr%d ip %s inbound-max-bw 0" % (i+1, ips[i]))
                self.spsessions[0].execute("system router rtr%d ip %s outbound-max-bw 1000" % (i+1, ips[i]))
        else:
            for i in range(8):
                self.spsessions[0].execute("no system router rtr%d" % (i + 1))
            for i in range(len(ips)):
                self.spsessions[0].execute("system router rtr%d create interface %s both" % (i+1, interfaces[i]))
                self.spsessions[0].execute("system router rtr%d ip %s /24 nexthop %s vlan 0" % (i+1, ips[i], nexthops[i]))
                #spsession.execute("system router rtr%d ip %s inbound-max-bw 0" % (i+1, ips[i]))
                self.spsessions[0].execute("system router rtr%d ip %s outbound-max-bw 1000" % (i+1, ips[i]))

    def configureVlan(self, spsession, vips, nexthops, vlans):
        for i in range(len(vips)):
            self.spsessions[0].execute("system router rtr%d ip %s /24 nexthop %s vlan %s" % (i+1, vips[i], nexthops[i], vlans[i]))
            #spsession.execute("system router rtr%d ip %s inbound-max-bw 0" % (i+1, vips[i]))
            self.spsessions[0].execute("system router rtr%d ip %s outbound-max-bw 1000" % (i+1, vips[i]))

    def configureInlineRouteMode(self, spsession, ips, nexthops, interfaces):
        if self.beyond817:
            for i in range(8):
                self.spsessions[0].execute("no system router rtr%d" % (i + 1))
            for i in range(len(ips)):
                self.spsessions[0].execute("system router rtr%d create interface %s %s" % (i + 1, interfaces[i], interfaces[i][0:3]))

            self.spsessions[0].execute("wr m", timeout=60)
            self.spsessions[0].execute("reboot noconfirm", timeout=60)
            session.waitForAppliancesToReboot([self.spsessions[0]])
            self.spsessions[0].close()
            time.sleep(30)
            self.spsessions[0] = ApplianceSession(self.sps[0])

            for i in range(len(ips)):
                self.spsessions[0].execute("system router rtr%d ip %s /24 nexthop %s vlan 0" % (i + 1, ips[i], nexthops[i]))
                self.spsessions[0].execute("system router rtr%d ip %s outbound-max-bw 1000" % (i + 1, ips[i]))
        else:
            for i in range(8):
                self.spsessions[0].execute("no system router rtr%d" % (i + 1))
            for i in range(len(ips)):
                self.spsessions[0].execute("system router rtr%d create interface %s %s" % (i+1, interfaces[i], interfaces[i][0:3]))
                self.spsessions[0].execute("system router rtr%d ip %s /24 nexthop %s vlan 0" % (i+1, ips[i], nexthops[i]))
                self.spsessions[0].execute("system router rtr%d ip %s outbound-max-bw 1000" % (i+1, ips[i]))

        self.spsessions[0].execute("system routing inline")

    def configEth1Interface(self, tgsession, ip, gateway):
        # GATEWAY = <redacted-ip>
        # TYPE = Ethernet
        # DEVICE = eth1
        # HWADDR = 00:0c:29:fb:91:ea
        # BOOTPROTO = none
        # NETMASK = 255.255.255.0
        # IPADDR = <redacted-ip>
        # ONBOOT = yes
        # USERCTL = no
        # PEERDNS = yes
        # IPV6INIT = no
        ifcfg_eth_content = tgsession.execute("cat /etc/sysconfig/network-scripts/ifcfg-eth1")
        self.step.genInfo(ifcfg_eth_content)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "HWADDR=" in line.upper() or "DEVICE=" in line.upper():
                ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("IPADDR=%s" % ip)
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append("GATEWAY=%s" % gateway)
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("ONBOOT=yes")
        tgsession.execute(
            "echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth1" % ("\r".join(ifcfg_eth_content_new)))
        self.step.genInfo("\r".join(ifcfg_eth_content_new))
        tgsession.execute("ifdown eth1")
        res = tgsession.execute_async("ifup eth1")
        while True:
            res = tgsession.execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)
        tgsession.execute("ifdown eth1:1;ifdown eth1:2")
