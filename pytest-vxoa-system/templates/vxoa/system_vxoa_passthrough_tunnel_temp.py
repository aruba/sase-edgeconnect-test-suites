from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

class SystemVxoaPassThroughTunnelTemp(object):
    """
    Steps of this template:
    1. Switch appliance to the target system mode
    2. Verify reboot is required on appliance
    3. Reboot appliance
    4. Verify appliance switches to the target system mode after reboot is done
    5. Configre network on TG if necessary
    6. Create tunnel between appliances
    7. Verify tunnel becomes up-active
    8. Run ping using tunnel.
    author: ytan
    """
    #Overload the 'init' method to initialize appliance variable
    def init_sps(self):
        self.spa = None
        self.other = None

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
        self.step.genInfo("Sleep 90 seconds.")
        time.sleep(90)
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
        self.spsessions[0].execute("wr m")
        self.spsessions[0].execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)
    
    #Overload the 'after' method to exeucte steps after testing
    def after(self):
        pass
        
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.init_sps()
        # Nodes info for both appliances
        self.sps = [dict(ApMgmGlobals.getApplianceByIndex(self.spa))]
        # CLI Sessions for both appliances
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = [None, None]
        self.tCli = TunnelsCli()
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.reboot_required = False
        self.vmInst = VmWareTools(self.drive_data['vm_host'][0], self.drive_data['vm_host'][1], self.drive_data['vm_host'][2], self.drive_data['vm_host'][3])
        self.flow_test_required = True
        self.bonding_enabled = False
        # Verify ip table when target mode is dual/tri inline router
        self.verify_ip_table = False
        # Switch from server to other modes, should configure network label on vm mgmt0 by invoking vmware APIs
        self.vm_config_required = False
        self.beyond817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        self.reboot_required = True if self.beyond817 else False
        self.skip_errors = True
        self.init()
        
    def systemVxoaPassThroughTunnelTemp(self):
        self.step.genStep("Get original mode configuration commands.")
        self.cmds = self.getOrigModeConfig()
        self.step.genInfo("Original mode configuration commands: %s." % self.cmds)

        self.tgs_info[0]['tgsess'].execute("ifdown eth1:1;ifdown eth1:2")

        # Switch appliance from current mode to target mode
        self.switchMode()
        self.reboot()

        if self.vm_config_required:
            self.configVmNetwork()
        else:
            time.sleep(90)
        self.spsessions[0] = ApplianceSession(self.sps[0])

        self.before()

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
        if self.verify_ip_table:
            self.step.genStep("Verify the passthrough route tables when testing with dual inline router mode and above.")
            self.step.genStep("Verify the WAN0 has the lowest metric for WAN Egress traffic.")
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
                        interface = re.findall(r'dev\s+(\S+)', line)[0]
            assert_equal(interface, 'wan0', "The interface with the lowest metric is %s." % interface)
            
        
        # Configure network on TG if necessary
        self.configTgNetwork()
        
        if self.flow_test_required:
            self.step.genStep("Create tunnel between appliances.")
            deleteTunnel(self.spsessions)
            self.tunnels = []
            for i, wanIP in enumerate(self.wanIPs):
                tunnel_a = "%s_to_%s_%s" % (self.sps[0]['name'], self.other, i)
                self.tunnels.append(tunnel_a)

                self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto no_encap" % (tunnel_a, wanIP[0], wanIP[1]))
                self.spsessions[0].execute("interface tunnel %s admin up" % tunnel_a)

            self.step.genStep("Verify tunnel(s) is up.")
            for tunnel in self.tunnels:
                assert_true(self.tCli.verifyTunnelUp(self.spsessions[0], tunnel))
        
            #self.step.genInfo("Sleep 15 seconds.")
            #time.sleep(15)
        
            # Run Script using ICMP traffic for tunnel.
            self.__startFlowsTesting()
        
        self.after()
        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            # Abort traffic and restore network configuration on TG
            if self.flow_test_required:
                pingAbort(self.tgs[0])
            self.restoreTgNetwork()
            clearAllTgInfos(self.tgs_info)
            
            # Restore route policy, tunnel, system mode
            if self.flow_test_required:
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                resetTunnel(self.spsessions, self.sps)
            list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
            time.sleep(15)
            list(map(lambda x: x.execute("write memory"), self.spsessions))
            self.reboot()
            list(map(lambda x: x.close(), self.spsessions))
            # Restore vm configuration
            if self.vm_config_required:
                self.restoreVmNetwork()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
    
    def __startFlowsTesting(self):
        for tgdpIP in self.tgdpIPs:
            self.tgs[0] = [x for x in self.tgs_info if x['datapath_ip'] == tgdpIP[0]][0]
            self.tgs[1] = [x for x in self.tgs_info if x['datapath_ip'] == tgdpIP[1]][0] 
            
            # Print interface configuration and IP table of TGs
            self.step.genStep("Print eth1 configuration and IP table of TGs.")
            for tg in self.tgs:
                self.step.genInfo("TG: %s" % tg['name'])
                self.step.genInfo("TG eth1 config: %s" % tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth1"))
                self.step.genInfo("TG IP table: %s" % tg['tgsess'].execute("ip route"))
            
            for i,tunnel in enumerate(self.tunnels):
                # Configure route policy with following destinations:

                # Send icmp traffic with specific destination
                self.step.genStep("Configure router policy, set destination to %s. Send icmp traffic." % (tunnel))
                list(map(lambda x: deleteRoutePolicies(x), self.spsessions))
                self.spsessions[0].execute("route-map map1 10 match matchstr src_ip:%s/32,dst_ip:%s/32" % (tgdpIP[0], tgdpIP[1]))
                self.spsessions[0].execute("route-map map1 10 set tunnel %s if-down pass-through" % tunnel)
                pinging(self.tgs[0], self.tgs[1])

                #self.step.genInfo("Sleep 10 seconds.")
                #time.sleep(10)

                self.step.genInfo("Verify one flow is generated.")
                self.step.genStep("Verify detail is correct for icmp flow via %s." % (tunnel))
                ports = ['0']
                assert_true(self.__verifyFlows(ports=ports, ips=[tgdpIP[0], tgdpIP[1]], prot="icmp", tunnel=self.tunnels[i]))

                pingAbort(self.tgs[0])
                # Reset flows
                flows = [x for x in applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows'] if sorted([tgdpIP[0], tgdpIP[1]]) == sorted([x[9], x[16]])]
                flows_id = [int(x[0]) for x in flows]
                self.step.genInfo("Reset flows: %s." % flows)
                appliancePostBySp(RestURL.FLOW_RESET, {"spIds":flows_id}, self.sps[0])

                self.step.genInfo("Verify no flow exist.")
                assert_true(self.__verifyNoFlows(ports=ports, ips=[tgdpIP[0], tgdpIP[1]], prot="icmp", tunnel=self.tunnels[i]))

    def __verifyNoFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        found = False
        for i in range(20):
            found = False
            self.flows = self.fCli.getFlows(self.spsessions[0], ports=ports)['Flows']
            self.step.genInfo("---------Loop %s: %s." % (i + 1, self.flows))
            if len(self.flows) == 0:
                return True
            else:
                for flow in self.flows:
                    if sorted([flow['ip1'], flow['ip2']]) == sorted(ips) and prot == flow['protocol'] and tunnel == flow['tunnel']:
                        found = True
                        break
                if found:
                    pass
                else:
                    return True
            time.sleep(10)
        return False

    def __verifyFlows(self, ports=None, ips=[], prot="icmp", tunnel=None):
        for i in range(20):
            self.flows = self.fCli.getFlows(self.spsessions[0], ports=ports)['Flows']
            self.step.genInfo("---------Loop %s: %s." % (i + 1, self.flows))
            if len(self.flows) == 0:
                pass
            else:
                for flow in self.flows:
                    if sorted([flow['ip1'], flow['ip2']]) == sorted(ips) and prot == flow['protocol'] and tunnel == flow['tunnel']:
                        return True
            time.sleep(10)
        return False

    def configureRouteMode(self, spsession, ips, nexthops, interfaces):
        spsession.execute("no cli default auto-logout")
        for i in range(8):
            spsession.execute("no system router rtr%d" % (i + 1))
        for i in range(len(ips)):
            spsession.execute("system router rtr%d create interface %s both" % (i+1, interfaces[i]))
            spsession.execute("system router rtr%d ip %s /24 nexthop %s vlan 0" % (i+1, ips[i], nexthops[i]))
            #spsession.execute("system router rtr%d ip %s inbound-max-bw 0" % (i+1, ips[i]))
            spsession.execute("system router rtr%d ip %s outbound-max-bw 1000" % (i+1, ips[i]))

    def configureVlan(self, spsession, vips, nexthops, vlans):
        for i in range(len(vips)):
            spsession.execute("system router rtr%d ip %s /24 nexthop %s vlan %s" % (i+1, vips[i], nexthops[i], vlans[i]))
            #spsession.execute("system router rtr%d ip %s inbound-max-bw 0" % (i+1, vips[i]))
            spsession.execute("system router rtr%d ip %s outbound-max-bw 1000" % (i+1, vips[i]))

    def configureInlineRouteMode(self, spsession, ips, nexthops, interfaces):
        for i in range(8):
            spsession.execute("no system router rtr%d" % (i + 1))
        for i in range(len(ips)):
            spsession.execute("system router rtr%d create interface %s %s" % (i+1, interfaces[i], interfaces[i][0:3]))
            spsession.execute("system router rtr%d ip %s /24 nexthop %s vlan 0" % (i+1, ips[i], nexthops[i]))
            #spsession.execute("system router rtr%d ip %s inbound-max-bw 0" % (i+1, ips[i]))
            spsession.execute("system router rtr%d ip %s outbound-max-bw 1000" % (i+1, ips[i]))
        spsession.execute("system routing inline")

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
