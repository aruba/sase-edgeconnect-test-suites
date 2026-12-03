import lab_credentials
from StcPython import StcPython
import pdb


# ############################# Traffic Genrators ################################
def generator_spirent(stc, Port_1, Port_2):
    Generator_1 = (stc.get(Port_1, 'children-Generator')).split(' ')[0]
    stc.config(Generator_1, \
               Active="TRUE", \
               LocalActive="TRUE", \
               Name="Traffic Generator 1")

    GeneratorConfig_1 = (stc.get(Generator_1, 'children-GeneratorConfig')).split(' ')[0]
    stc.config(GeneratorConfig_1, \
               SchedulingMode="RATE_BASED", \
               AdvancedInterleaving="FALSE", \
               Duration="30", \
               DurationMode="CONTINUOUS")

    Generator_2 = (stc.get(Port_2, 'children-Generator')).split(' ')[0]
    stc.config(Generator_2, \
               Active="TRUE", \
               LocalActive="TRUE", \
               Name="Traffic Generator 2")

    GeneratorConfig_2 = (stc.get(Generator_2, 'children-GeneratorConfig')).split(' ')[0]
    stc.config(GeneratorConfig_2, \
               SchedulingMode="RATE_BASED", \
               AdvancedInterleaving="FALSE", \
               Duration="30", \
               DurationMode="CONTINUOUS")
    return Generator_1, Generator_2


# ##################### Device port 1 ##################################
def emulated_device_spirent(stc, project, ipAddr, ipGw, numHosts, pfLen='24'):
    emulatedDevice = stc.create("EmulatedDevice", under=project, \
                                DeviceCount=str(numHosts), \
                                EnablePingResponse="FALSE", \
                                RouterId=(lab_credentials.get('ip_2971')), \
                                RouterIdStep=(lab_credentials.get('ip_0001')), \
                                Ipv6RouterId=(lab_credentials.get('ip6_0064')), \
                                Ipv6RouterIdStep=(lab_credentials.get('ip6_0004')), \
                                ReadOnly="FALSE", \
                                Active="TRUE", \
                                LocalActive="TRUE", \
                                Name="Device %s" % ipAddr.rsplit('.', 1)[0])

    Ipv4If_3 = stc.create("Ipv4If", under=emulatedDevice, \
                          Address=ipAddr, \
                          AddrStep=(lab_credentials.get('ip_0001')), \
                          AddrStepMask=(("255.255.255.255")), \
                          SkipReserved="TRUE", \
                          AddrList="", \
                          AddrRepeatCount="0", \
                          AddrResolver="default", \
                          PrefixLength=pfLen, \
                          # PrefixLength="14", \
                          UsePortDefaultIpv4Gateway="FALSE", \
                          Gateway=ipGw, \
                          GatewayStep=(("0.0.0.0")), \
                          GatewayRepeatCount="0", \
                          GatewayRecycleCount="0", \
                          UseIpAddrRangeSettingsForGateway="FALSE", \
                          GatewayList="", \
                          ResolveGatewayMac="TRUE", \
                          GatewayMac=("00:1b:bc:01:21:00"), \
                          GatewayMacResolver="default", \
                          Ttl="255", \
                          TosType="TOS", \
                          Tos="192", \
                          NeedsAuthentication="FALSE", \
                          IfCountPerLowerIf="1", \
                          IfRecycleCount="0", \
                          IsDecorated="FALSE", \
                          IsLoopbackIf="FALSE", \
                          IsRange="TRUE", \
                          IsDirectlyConnected="TRUE", \
                          Active="TRUE", \
                          LocalActive="TRUE", \
                          Name="IPv4 %s" % ipAddr.rsplit('.', 1)[0])

    EthIIIf_3 = stc.create("EthIIIf", under=emulatedDevice, \
                           SourceMac=("00:10:94:00:00:05"), \
                           SrcMacStep=("00:00:00:00:00:01"), \
                           SrcMacList="", \
                           SrcMacStepMask=("00:00:ff:ff:ff:ff"), \
                           SrcMacRepeatCount="0", \
                           Authenticator="default", \
                           UseDefaultPhyMac="FALSE", \
                           IfCountPerLowerIf="1", \
                           IfRecycleCount="0", \
                           IsDecorated="FALSE", \
                           IsLoopbackIf="FALSE", \
                           IsRange="TRUE", \
                           IsDirectlyConnected="TRUE", \
                           Active="TRUE", \
                           LocalActive="TRUE", \
                           Name="EthernetII %s" % ipAddr.rsplit('.', 1)[0])
    return emulatedDevice, Ipv4If_3, EthIIIf_3


# #################### StreamBlock ports 1 & 2 ############################
# EnableStreamOnlyGeneration False to run 1 million flows???
def stream_block_spirent(stc, port, ipGw, sbName, frameLength, frameMode="FIXED", ESOG="TRUE"):
    streamBlock = stc.create("StreamBlock", under=port, \
                             IsControlledByGenerator="TRUE", \
                             ControlledBy="generator", \
                             TrafficPattern="PAIR", \
                             EndpointMapping="ONE_TO_ONE", \
                             EnableStreamOnlyGeneration=ESOG, \
                             # EnableStreamOnlyGeneration="FALSE", \  # set false for hosts > 1000
                             EnableBidirectionalTraffic="FALSE", \
                             EqualRxPortDistribution="FALSE", \
                             EnableTxPortSendingTrafficToSelf="FALSE", \
                             EnableControlPlane="FALSE", \
                             InsertSig="TRUE", \
                             # InsertSig=FALSE no results to determin dropped packets
                             FrameLengthMode=frameMode, \
                             FixedFrameLength=str(frameLength), \
                             MinFrameLength="54", \
                             MaxFrameLength="1440", \
                             StepFrameLength="1", \
                             FillType="CONSTANT", \
                             ConstantFillPattern="0", \
                             EnableFcsErrorInsertion="FALSE", \
                             ShowAllHeaders="FALSE", \
                             AllowInvalidHeaders="FALSE", \
                             AutoSelectTunnel="FALSE", \
                             ByPassSimpleIpSubnetChecking="FALSE", \
                             EnableHighSpeedResultAnalysis="TRUE", \
                             EnableBackBoneTrafficSendToSelf="TRUE", \
                             EnableResolveDestMacAddress="TRUE", \
                             AdvancedInterleavingGroup="0", \
                             DisableTunnelBinding="FALSE", \
                             EnableCustomPfc="FALSE", \
                             CustomPfcPriority="0", \
                             FrameConfig="", \
                             Active="TRUE", \
                             LocalActive="TRUE", \
                             Name="StreamBlock 8-3")

    hipv41 = stc.create("ipv4:IPv4", under=streamBlock)
    stc.config(hipv41, name=sbName, gateway=ipGw)
    htosdiffserv3 = stc.create("tosDiffserv", under=hipv41)
    htos3 = stc.create("tos", under=htosdiffserv3)
    stc.config(htos3, precedence="6")

    return streamBlock


def SpirentFrameSizeAndRateChange(stc, streamblock, frameRate, frameSize, port=None):
    if 1:
        hStreamBlockLoadProfile = stc.get(streamblock, 'affiliationstreamblockloadprofile-Targets')
        stc.config(hStreamBlockLoadProfile, Load=str(frameRate), LoadUnit="MEGABITS_PER_SECOND")
        stc.config(streamblock, FrameLengthMode='FIXED', FixedFrameLength=str(frameSize))
        stc.apply()
    else:
        hGenerator1 = stc.get(port, "children-Generator")
        hGeneratorConfig1 = stc.get(hGenerator1, "children-GeneratorConfig")
        stc.config(hGeneratorConfig1, fixedload=str(frameRate), loadunit="MEGABITS_PER_SECOND")  # "100"
        stc.config(streamblock, FrameLengthMode='FIXED', FixedFrameLength=str(frameSize))  # "512"
        stc.apply()


def SpirentImixFrameSizeAndRateChange(stc, streamblock, frameRate, frame_dist_stream):
    if 1:
        hProject = stc.get("system1", "children-project")
        hStreamBlockLoadProfile = stc.get(streamblock, "affiliationstreamblockloadprofile-Targets")
        stc.config(hStreamBlockLoadProfile, Load=str(frameRate), LoadUnit="MEGABITS_PER_SECOND")
        stc.config(streamblock, **frame_dist_stream)
        stc.perform("saveAsXml", config="system1", Filename="/media/sf_workspace/selenium/tools/trunk/yourFileName.xml")
        stc.apply()
    elif 0:
        hProject = stc.get("system1", "children-project")
        streamblock_list = []

        hStreamBlockLoadProfile = stc.get(streamblock, 'affiliationstreamblockloadprofile-Targets')
        # ## create frame length distribution ###
        imix_custom = stc.create("FrameLengthDistribution", Name="imix_custom", under=hProject)
        fr_dist = stc.get(imix_custom, "children-FrameLengthDistributionSlot")
        stc.create("FrameLengthDistributionSlot", FixedFrameLength=54, Weight=7, under=imix_custom)  # 72
        stc.create("FrameLengthDistributionSlot", FixedFrameLength=576, Weight=4, under=imix_custom)
        stc.create("FrameLengthDistributionSlot", FixedFrameLength=1440, Weight=1, under=imix_custom)  # 1500
        frame_dist_stream = {"AffiliationFrameLengthDistribution": imix_custom}

        StreamBlock_1 = stc.create("streamBlock", under=port, insertSig="true", frameConfig="",
                                   frameLengthMode=frameMode)
        stream_configLoadProfil = stc.get(StreamBlock_1, "affiliationstreamblockloadprofile-Targets")
        stc.config(stream_configLoadProfil, LoadUnit="MEGABITS_PER_SECOND", Load=frameSize)
        streamblock_list.append(StreamBlock_1)
        # streamblock_list = [StreamBlock_1]
        stc.config(StreamBlock_1, **frame_dist_stream)
        stc.perform("saveAsXml", config="system1", Filename="/media/sf_workspace/selenium/tools/trunk/yourFileName.xml")
        stc.apply()


def clearSpirentResults(stc, pList):
    stc.perform("ResultsClearAll", portlist=pList)


