<?xml version='1.0' encoding='UTF-8'?>
<DataRoot ContentVersion="11.0.6.0" FileName="" FormatVersion="1.1.0.0" RuntimeVersion="11.0.12.0">
    <Objects>
        <AlleyWestRetainingWall>
            <Attributes>
                <AttrObjectColor>
                    <Data t="2" v="[0.480000,0.520000,0.530000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,1,5,0,2,1,0,4,6,0,5,4,0,6,2,1,2,3,1,3,5,2,3,7,2,7,6,3,7,5,4,5,7,4,7,6]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[-2.630000,-0.200000,0.150000,-2.630000,-0.200000,39.850000,-2.630000,6.550000,0.150000,-2.630000,6.550000,39.850000,-2.530000,-0.200000,0.150000,-2.530000,-0.200000,39.850000,-2.530000,6.550000,0.150000,-2.530000,6.550000,39.850000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="0766f3a6-a2a6-4b82-908a-d3a33fe3b993" />
            <ID t="1" v="22" />
            <Name t="3" v="AlleyWestRetainingWall" />
            <ObjectSubType t="3" v="VisOnlyActor" />
            <ObjectType t="3" v="Actor" />
        </AlleyWestRetainingWall>
        <CandidatePedestrians>
            <Attributes>
                <AttrObjectColor>
                    <Data t="2" v="[0.854902,0.666667,0.509804,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrProfileAction>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrProfileAction>
                <AttrProfileAvatar>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrProfileAvatar>
                <AttrProfileDirectionBias>
                    <Data>
                        <EnumString t="3" v="DirectionBiasRightStrong" />
                        <EnumValue t="1" v="4" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrProfileDirectionBias>
                <AttrProfileHeightDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[1.750000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileHeightDistribution>
                <AttrProfileHorizontalCostDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[0.750000,1.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileHorizontalCostDistribution>
                <AttrProfileMaxAcceleration>
                    <Data t="2" v="3.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrProfileMaxAcceleration>
                <AttrProfileMaxTurnRateInDegrees>
                    <Data t="2" v="45.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrProfileMaxTurnRateInDegrees>
                <AttrProfileMovementStandard>
                    <Data>
                        <EnumString t="3" v="MovementStandardFruin" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrProfileMovementStandard>
                <AttrProfileNetwork>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrProfileNetwork>
                <AttrProfilePersonalSpaceDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[2.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfilePersonalSpaceDistribution>
                <AttrProfilePersonalSpaceEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrProfilePersonalSpaceEnabled>
                <AttrProfileProcessingCostDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[0.750000,1.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileProcessingCostDistribution>
                <AttrProfileProfileType>
                    <Data>
                        <EnumString t="3" v="ProfileTypeFruinCommuter" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrProfileProfileType>
                <AttrProfileQueueCostDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[0.750000,1.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileQueueCostDistribution>
                <AttrProfileRadiusDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[0.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileRadiusDistribution>
                <AttrProfileRadiusType>
                    <Data>
                        <EnumString t="3" v="RadiusTypeFruinCommuter" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrProfileRadiusType>
                <AttrProfileShuffleSpeedFactor>
                    <Data t="2" v="0.100000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrProfileShuffleSpeedFactor>
                <AttrProfileSpeedDistribution>
                    <Data>
                        
                        <Type t="3" v="Normal" />
                        <Values t="2" v="[0.650000,2.050000,1.350000,0.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileSpeedDistribution>
                <AttrProfileSpeedType>
                    <Data>
                        <EnumString t="3" v="SpeedTypeFruinCommuter" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrProfileSpeedType>
                <AttrProfileUseDefaultNetwork>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrProfileUseDefaultNetwork>
                <AttrProfileVerticalCostDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[0.750000,1.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileVerticalCostDistribution>
            </Attributes>
            <GlobalID t="3" v="9a3bafb3-bf46-44e3-a185-245616aa4f26" />
            <ID t="1" v="4" />
            <Name t="3" v="CandidatePedestrians" />
            <ObjectSubType t="3" v="Profile" />
            <ObjectType t="3" v="Profile" />
        </CandidatePedestrians>
        <DefaultProfile>
            <Attributes>
                <AttrObjectColor>
                    <Data t="2" v="[0.854902,0.666667,0.509804,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrProfileAction>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrProfileAction>
                <AttrProfileAvatar>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrProfileAvatar>
                <AttrProfileDirectionBias>
                    <Data>
                        <EnumString t="3" v="DirectionBiasRightStrong" />
                        <EnumValue t="1" v="4" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrProfileDirectionBias>
                <AttrProfileHeightDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[1.750000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileHeightDistribution>
                <AttrProfileHorizontalCostDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[0.750000,1.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileHorizontalCostDistribution>
                <AttrProfileMaxAcceleration>
                    <Data t="2" v="3.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrProfileMaxAcceleration>
                <AttrProfileMaxTurnRateInDegrees>
                    <Data t="2" v="45.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrProfileMaxTurnRateInDegrees>
                <AttrProfileMovementStandard>
                    <Data>
                        <EnumString t="3" v="MovementStandardFruin" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrProfileMovementStandard>
                <AttrProfileNetwork>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrProfileNetwork>
                <AttrProfilePersonalSpaceDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[2.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfilePersonalSpaceDistribution>
                <AttrProfilePersonalSpaceEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrProfilePersonalSpaceEnabled>
                <AttrProfileProcessingCostDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[0.750000,1.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileProcessingCostDistribution>
                <AttrProfileProfileType>
                    <Data>
                        <EnumString t="3" v="ProfileTypeFruinCommuter" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrProfileProfileType>
                <AttrProfileQueueCostDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[0.750000,1.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileQueueCostDistribution>
                <AttrProfileRadiusDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[0.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileRadiusDistribution>
                <AttrProfileRadiusType>
                    <Data>
                        <EnumString t="3" v="RadiusTypeFruinCommuter" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrProfileRadiusType>
                <AttrProfileShuffleSpeedFactor>
                    <Data t="2" v="0.100000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrProfileShuffleSpeedFactor>
                <AttrProfileSpeedDistribution>
                    <Data>
                        
                        <Type t="3" v="Normal" />
                        <Values t="2" v="[0.650000,2.050000,1.350000,0.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileSpeedDistribution>
                <AttrProfileSpeedType>
                    <Data>
                        <EnumString t="3" v="SpeedTypeFruinCommuter" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrProfileSpeedType>
                <AttrProfileUseDefaultNetwork>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrProfileUseDefaultNetwork>
                <AttrProfileVerticalCostDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[0.750000,1.250000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrProfileVerticalCostDistribution>
            </Attributes>
            <GlobalID t="3" v="a83e5662-81c5-4e8d-9823-a6e9fb979967" />
            <ID t="1" v="0" />
            <Name t="3" v="DefaultProfile" />
            <ObjectSubType t="3" v="Profile" />
            <ObjectType t="3" v="Profile" />
        </DefaultProfile>
        <HamiltonHotelEast>
            <Attributes>
                <AttrObjectColor>
                    <Data t="2" v="[0.700000,0.670000,0.600000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,1,5,0,2,1,0,4,6,0,5,4,0,6,2,1,2,3,1,3,5,2,3,7,2,7,6,3,7,5,4,5,7,4,7,6]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[2.650000,-0.150000,0.250000,2.650000,-0.150000,39.700000,2.650000,12.500000,0.250000,2.650000,12.500000,39.700000,35.000000,-0.150000,0.250000,35.000000,-0.150000,39.700000,35.000000,12.500000,0.250000,35.000000,12.500000,39.700000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="fca74723-c7a5-493e-a3b2-e86b8fa6d471" />
            <ID t="1" v="16" />
            <Name t="3" v="HamiltonHotelEast" />
            <ObjectSubType t="3" v="VisOnlyActor" />
            <ObjectType t="3" v="Actor" />
        </HamiltonHotelEast>
        <HamiltonWestAlley>
            <Attributes>
                <AttrCEActorActionAlphaEnter>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrCEActorActionAlphaEnter>
                <AttrCEActorActionAlphaExit>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrCEActorActionAlphaExit>
                <AttrCEActorActionOmegaEnter>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrCEActorActionOmegaEnter>
                <AttrCEActorActionOmegaExit>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrCEActorActionOmegaExit>
                <AttrCEActorBank>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrCEActorBank>
                <AttrCEActorControlFlowEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrCEActorControlFlowEnabled>
                <AttrCEActorControlFlowRate>
                    <Data t="2" v="100.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrCEActorControlFlowRate>
                <AttrCEActorControlFlowRatePerMeter>
                    <Data t="2" v="50.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrCEActorControlFlowRatePerMeter>
                <AttrCEActorControlFlowType>
                    <Data>
                        <EnumString t="3" v="FlowRateAbsolute" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrCEActorControlFlowType>
                <AttrCEActorDelayInDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrCEActorDelayInDistribution>
                <AttrCEActorDelayOutDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrCEActorDelayOutDistribution>
                <AttrCEActorDirection>
                    <Data>
                        <EnumString t="3" v="DirectionBidirectional" />
                        <EnumValue t="1" v="2" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrCEActorDirection>
                <AttrCEActorGateCost>
                    <Data t="2" v="20.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrCEActorGateCost>
                <AttrCEActorGateDefaultState>
                    <Data>
                        <EnumString t="3" v="CommandClose" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrCEActorGateDefaultState>
                <AttrCEActorGateEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrCEActorGateEnabled>
                <AttrCEActorGateIgnoreOthersWhenWaiting>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrCEActorGateIgnoreOthersWhenWaiting>
                <AttrCEActorGateWaitStyle>
                    <Data>
                        <WaitStyleType t="3" v="WaitFocus" />
                    </Data>
                    <Type t="3" v="DataTypeWaitStyle" />
                </AttrCEActorGateWaitStyle>
                <AttrCEActorMarshalEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrCEActorMarshalEnabled>
                <AttrCEActorOpposingFlowCostFactor>
                    <Data t="2" v="1.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrCEActorOpposingFlowCostFactor>
                <AttrCEActorPerimeters>
                    <Data t="3" v="[]" />
                    <Type t="3" v="DataTypeSetGlobalID" />
                </AttrCEActorPerimeters>
                <AttrCEActorPriorityCommitWhenWaiting>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrCEActorPriorityCommitWhenWaiting>
                <AttrCEActorPriorityCost>
                    <Data t="2" v="10.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrCEActorPriorityCost>
                <AttrCEActorPriorityDirection>
                    <Data>
                        <EnumString t="3" v="DirectionAlphaToOmega" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrCEActorPriorityDirection>
                <AttrCEActorPriorityDistance>
                    <Data t="2" v="1.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrCEActorPriorityDistance>
                <AttrCEActorPriorityEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrCEActorPriorityEnabled>
                <AttrCEActorPriorityPrimaryYieldToSecondary>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrCEActorPriorityPrimaryYieldToSecondary>
                <AttrCEActorPrioritySecondaryClearArea>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrCEActorPrioritySecondaryClearArea>
                <AttrCEActorPrioritySecondsUntilOpen>
                    <Data t="2" v="2.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrCEActorPrioritySecondsUntilOpen>
                <AttrDrawCEDirection>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawCEDirection>
                <AttrDrawFlagGate>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawFlagGate>
                <AttrDrawFlagGoalLine>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawFlagGoalLine>
                <AttrDrawPriorityFlow>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawPriorityFlow>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrNetworkActorDistanceCost>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrNetworkActorDistanceCost>
                <AttrNetworkActorQueueCostFactor>
                    <Data t="2" v="1.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrNetworkActorQueueCostFactor>
                <AttrNetworkZonesAsPrimaryMember>
                    <Data t="3" v="[]" />
                    <Type t="3" v="DataTypeSetGlobalID" />
                </AttrNetworkZonesAsPrimaryMember>
                <AttrObjectColor>
                    <Data t="2" v="[0.720000,0.620000,0.470000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrSurfaceMapResolution>
                    <Data>
                        <EnumString t="3" v="SurfaceMapResolution10cm" />
                        <EnumValue t="1" v="2" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrSurfaceMapResolution>
                <AttrVerticalCEActorRiseAngle>
                    <Data t="2" v="36.800000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrVerticalCEActorRiseAngle>
                <AttrVerticalCEActorRiseAngleUseCustom>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVerticalCEActorRiseAngleUseCustom>
                <AttrVisible>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
                <AttrWalkableActorIsIgnoreBarrieres>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorIsIgnoreBarrieres>
                <AttrWalkableActorIsIgnoreNeighbors>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorIsIgnoreNeighbors>
                <AttrWalkableActorIsVirtual>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorIsVirtual>
                <AttrWalkableActorLocalAgentRadius>
                    <Data t="2" v="0.250000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrWalkableActorLocalAgentRadius>
                <AttrWalkableActorLocalAgentRadiusEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalAgentRadiusEnabled>
                <AttrWalkableActorLocalDirectionBias>
                    <Data>
                        <EnumString t="3" v="DirectionBiasRightStrong" />
                        <EnumValue t="1" v="4" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrWalkableActorLocalDirectionBias>
                <AttrWalkableActorLocalDirectionBiasEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalDirectionBiasEnabled>
                <AttrWalkableActorLocalMaxSpeedDown>
                    <Data t="2" v="1.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrWalkableActorLocalMaxSpeedDown>
                <AttrWalkableActorLocalMaxSpeedEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalMaxSpeedEnabled>
                <AttrWalkableActorLocalMaxSpeedUp>
                    <Data t="2" v="1.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrWalkableActorLocalMaxSpeedUp>
                <AttrWalkableActorLocalMovementStandard>
                    <Data>
                        <EnumString t="3" v="MovementStandardFruin" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrWalkableActorLocalMovementStandard>
                <AttrWalkableActorLocalMovementStandardEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalMovementStandardEnabled>
            </Attributes>
            <Body>
                <Attributes>
                    <AttrCEActorGoalPointPositions>
                        <Data t="2" v="[-2.385000000,0.120000000,-1.000000000,2.385000000,0.120000000,-1.000000000,2.460000000,6.455377613,41.000000000,-2.460000000,6.455377613,41.000000000]" />
                        <Type t="3" v="DataTypeVectorDouble" />
                    </AttrCEActorGoalPointPositions>
                    <AttrCEActorGoalVertexIndices>
                        <Data t="1" v="[0, 6, 11, 5]" />
                        <Type t="3" v="DataTypeVectorInt" />
                    </AttrCEActorGoalVertexIndices>
                </Attributes>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,1,7,0,7,6,1,2,8,1,8,7,2,3,9,2,9,8,3,4,10,3,10,9,4,5,11,4,11,10]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[-2.385000,0.120000,-1.000000,-2.385000,0.120000,0.000000,-1.600000,1.703844,10.000000,-1.625000,4.237995,26.000000,-2.460000,6.455378,40.000000,-2.460000,6.455378,41.000000,2.385000,0.120000,-1.000000,2.385000,0.120000,0.000000,1.600000,1.703844,10.000000,1.625000,4.237995,26.000000,2.460000,6.455378,40.000000,2.460000,6.455378,41.000000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="479dfe11-d4b6-4f5d-8a1e-338c47242905" />
            <ID t="1" v="3" />
            <Name t="3" v="HamiltonWestAlley" />
            <ObjectSubType t="3" v="RampActor" />
            <ObjectType t="3" v="Actor" />
        </HamiltonWestAlley>
        <ItaewonRoSouth>
            <Attributes>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrNetworkActorDistanceCost>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrNetworkActorDistanceCost>
                <AttrNetworkMemberActionEnter>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrNetworkMemberActionEnter>
                <AttrNetworkMemberActionExit>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrNetworkMemberActionExit>
                <AttrNetworkZonesAsPrimaryMember>
                    <Data t="3" v="[]" />
                    <Type t="3" v="DataTypeSetGlobalID" />
                </AttrNetworkZonesAsPrimaryMember>
                <AttrObjectColor>
                    <Data t="2" v="[0.440000,0.520000,0.560000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrSurfaceMapResolution>
                    <Data>
                        <EnumString t="3" v="SurfaceMapResolution10cm" />
                        <EnumValue t="1" v="2" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrSurfaceMapResolution>
                <AttrVisible>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
                <AttrWalkableActorIsIgnoreBarrieres>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorIsIgnoreBarrieres>
                <AttrWalkableActorIsIgnoreNeighbors>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorIsIgnoreNeighbors>
                <AttrWalkableActorIsVirtual>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorIsVirtual>
                <AttrWalkableActorLocalAgentRadius>
                    <Data t="2" v="0.250000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrWalkableActorLocalAgentRadius>
                <AttrWalkableActorLocalAgentRadiusEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalAgentRadiusEnabled>
                <AttrWalkableActorLocalDirectionBias>
                    <Data>
                        <EnumString t="3" v="DirectionBiasRightStrong" />
                        <EnumValue t="1" v="4" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrWalkableActorLocalDirectionBias>
                <AttrWalkableActorLocalDirectionBiasEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalDirectionBiasEnabled>
                <AttrWalkableActorLocalMaxSpeedEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalMaxSpeedEnabled>
                <AttrWalkableActorLocalMaxSpeedFlat>
                    <Data t="2" v="1.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrWalkableActorLocalMaxSpeedFlat>
                <AttrWalkableActorLocalMovementStandard>
                    <Data>
                        <EnumString t="3" v="MovementStandardFruin" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrWalkableActorLocalMovementStandard>
                <AttrWalkableActorLocalMovementStandardEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalMovementStandardEnabled>
            </Attributes>
            <Body>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,2,1,0,3,2]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[-52.000000,0.000000,0.000000,-52.000000,0.000000,-15.000000,52.000000,0.000000,-15.000000,52.000000,0.000000,0.000000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="bba95318-865c-41e9-aa76-10a33b4e8fa2" />
            <ID t="1" v="1" />
            <Name t="3" v="ItaewonRoSouth" />
            <ObjectSubType t="3" v="FloorActor" />
            <ObjectType t="3" v="Actor" />
        </ItaewonRoSouth>
        <ItaewonStationExit1SurfaceMarker>
            <Attributes>
                <AttrObjectColor>
                    <Data t="2" v="[0.160000,0.400000,0.460000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,1,5,0,2,1,0,4,6,0,5,4,0,6,2,1,2,3,1,3,5,2,3,7,2,7,6,3,7,5,4,5,7,4,7,6]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[20.000000,0.020000,-5.400000,20.000000,0.020000,-4.500000,20.000000,1.200000,-5.400000,20.000000,1.200000,-4.500000,24.000000,0.020000,-5.400000,24.000000,0.020000,-4.500000,24.000000,1.200000,-5.400000,24.000000,1.200000,-4.500000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="d5282f5d-cae6-4dd9-bff2-6350b6bb31f6" />
            <ID t="1" v="21" />
            <Name t="3" v="ItaewonStationExit1SurfaceMarker" />
            <ObjectSubType t="3" v="VisOnlyActor" />
            <ObjectType t="3" v="Actor" />
        </ItaewonStationExit1SurfaceMarker>
        <NorthEast>
            <Attributes>
                <AttrDrawFlagGoalLine>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawFlagGoalLine>
                <AttrDrawStartAngle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawStartAngle>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrNetworkActorDistanceCost>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrNetworkActorDistanceCost>
                <AttrObjectColor>
                    <Data t="2" v="[0.000000,0.533000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrPortalActionEnter>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrPortalActionEnter>
                <AttrPortalActionWaypoint>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrPortalActionWaypoint>
                <AttrPortalDistribution>
                    <Data>
                        <EnumString t="3" v="DistributionAlongLine" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrPortalDistribution>
                <AttrPortalNetworkBehavior>
                    <Data>
                        <EnumString t="3" v="NetworkBehaviorEntranceAndWaypoint" />
                        <EnumValue t="1" v="2" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrPortalNetworkBehavior>
                <AttrPortalSpawnAngleDegrees>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrPortalSpawnAngleDegrees>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Attributes>
                    <AttrPortalGoalEdgeIndices>
                        <Data t="1" v="[0,4]" />
                        <Type t="3" v="DataTypeVectorInt" />
                    </AttrPortalGoalEdgeIndices>
                    <AttrPortalGoalPointPositions>
                        <Data t="2" v="[46.800000,6.345378,43.000000,49.200000,6.345378,43.000000]" />
                        <Type t="3" v="DataTypeVectorDouble" />
                    </AttrPortalGoalPointPositions>
                </Attributes>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,2,1,0,3,2]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[46.600000,6.335378,44.250000,46.600000,6.335378,41.750000,49.400000,6.335378,41.750000,49.400000,6.335378,44.250000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="fb44ffee-f0e5-467b-9349-b089426b6646" />
            <ID t="1" v="9" />
            <Name t="3" v="NorthEast" />
            <ObjectSubType t="3" v="PortalActor" />
            <ObjectType t="3" v="Actor" />
        </NorthEast>
        <NorthWest>
            <Attributes>
                <AttrDrawFlagGoalLine>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawFlagGoalLine>
                <AttrDrawStartAngle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawStartAngle>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrNetworkActorDistanceCost>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrNetworkActorDistanceCost>
                <AttrObjectColor>
                    <Data t="2" v="[0.000000,0.533000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrPortalActionEnter>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrPortalActionEnter>
                <AttrPortalActionWaypoint>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrPortalActionWaypoint>
                <AttrPortalDistribution>
                    <Data>
                        <EnumString t="3" v="DistributionAlongLine" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrPortalDistribution>
                <AttrPortalNetworkBehavior>
                    <Data>
                        <EnumString t="3" v="NetworkBehaviorEntranceAndWaypoint" />
                        <EnumValue t="1" v="2" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrPortalNetworkBehavior>
                <AttrPortalSpawnAngleDegrees>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrPortalSpawnAngleDegrees>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Attributes>
                    <AttrPortalGoalEdgeIndices>
                        <Data t="1" v="[0,4]" />
                        <Type t="3" v="DataTypeVectorInt" />
                    </AttrPortalGoalEdgeIndices>
                    <AttrPortalGoalPointPositions>
                        <Data t="2" v="[-49.200000,6.345378,43.000000,-46.800000,6.345378,43.000000]" />
                        <Type t="3" v="DataTypeVectorDouble" />
                    </AttrPortalGoalPointPositions>
                </Attributes>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,2,1,0,3,2]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[-49.400000,6.335378,44.250000,-49.400000,6.335378,41.750000,-46.600000,6.335378,41.750000,-46.600000,6.335378,44.250000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="11ca7232-2505-4307-b791-e52b4700f43d" />
            <ID t="1" v="8" />
            <Name t="3" v="NorthWest" />
            <ObjectSubType t="3" v="PortalActor" />
            <ObjectType t="3" v="Actor" />
        </NorthWest>
        <Q1_South_West_to_East>
            <Attributes>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrEventBirthAction>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrEventBirthAction>
                <AttrEventBirthProfile>
                    <Data t="3" v="9a3bafb3-bf46-44e3-a185-245616aa4f26" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrEventBirthProfile>
                <AttrEventColorScheme>
                    <Data>
                        <FallbackData>
                            <Color t="2" v="[0.000000,0.000000,0.000000,0.000000]" />
                        </FallbackData>
                        <Rules />
                        <UseFallbackData t="0" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeTestColorScheme" />
                </AttrEventColorScheme>
                <AttrEventColorType>
                    <Data>
                        <EnumString t="3" v="EventColorObjectEqual" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventColorType>
                <AttrEventDemandType>
                    <Data>
                        <EnumString t="3" v="DemandInterval" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDemandType>
                <AttrEventDemandWeightData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventDemandWeightData>
                <AttrEventDestinationType>
                    <Data>
                        <EnumString t="3" v="DestinationAssigned" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDestinationType>
                <AttrEventDurationDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[60.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventDurationDistribution>
                <AttrEventPopulationByDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByDestination>
                <AttrEventPopulationByOrigin>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOrigin>
                <AttrEventPopulationByOriginDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOriginDestination>
                <AttrEventPopulationCount>
                    <Data t="1" v="22" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCount>
                <AttrEventPopulationCountByPortal>
                    <Data t="1" v="1" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCountByPortal>
                <AttrEventPopulationCountType>
                    <Data>
                        <EnumString t="3" v="PopulationCountTotal" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventPopulationCountType>
                <AttrEventPopulationDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[50.000000,100.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventPopulationDistribution>
                <AttrEventPopulationScheduleData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationScheduleData>
                <AttrEventStartTrigger>
                    <Data>
                        <CompareType t="3" v="CompareEqual" />
                        <CooldownSeconds t="1" v="0" />
                        <TimeReference>
                            <GlobalID t="3" v="00000000-0000-0000-0000-000000000000" />
                            <TimeInSeconds t="3" v="00:00:02" />
                            <TimeType t="3" v="TimeAbsolute" />
                        </TimeReference>
                        <TriggerType t="3" v="TriggerTimeAbsolute" />
                    </Data>
                    <Type t="3" v="DataTypeTrigger" />
                </AttrEventStartTrigger>
                <AttrEventWeightedDestinations>
                    <Data>
                        <GlobalIDs t="3" v="[f7ba83a6-4809-4a23-a464-490d54cefe3d]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedDestinations>
                <AttrEventWeightedOrigins>
                    <Data>
                        <GlobalIDs t="3" v="[8e076e9a-967e-4796-82db-83f6154b8921]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedOrigins>
                <AttrObjectColor>
                    <Data t="2" v="[1.000000,0.500000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
            </Attributes>
            <GlobalID t="3" v="23964fcb-68f2-402d-9fb7-8f24de371826" />
            <ID t="1" v="10" />
            <Name t="3" v="Q1_South_West_to_East" />
            <ObjectSubType t="3" v="EventJourney" />
            <ObjectType t="3" v="Event" />
        </Q1_South_West_to_East>
        <Q2_South_East_to_West>
            <Attributes>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrEventBirthAction>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrEventBirthAction>
                <AttrEventBirthProfile>
                    <Data t="3" v="9a3bafb3-bf46-44e3-a185-245616aa4f26" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrEventBirthProfile>
                <AttrEventColorScheme>
                    <Data>
                        <FallbackData>
                            <Color t="2" v="[0.000000,0.000000,0.000000,0.000000]" />
                        </FallbackData>
                        <Rules />
                        <UseFallbackData t="0" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeTestColorScheme" />
                </AttrEventColorScheme>
                <AttrEventColorType>
                    <Data>
                        <EnumString t="3" v="EventColorObjectEqual" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventColorType>
                <AttrEventDemandType>
                    <Data>
                        <EnumString t="3" v="DemandInterval" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDemandType>
                <AttrEventDemandWeightData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventDemandWeightData>
                <AttrEventDestinationType>
                    <Data>
                        <EnumString t="3" v="DestinationAssigned" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDestinationType>
                <AttrEventDurationDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[60.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventDurationDistribution>
                <AttrEventPopulationByDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByDestination>
                <AttrEventPopulationByOrigin>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOrigin>
                <AttrEventPopulationByOriginDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOriginDestination>
                <AttrEventPopulationCount>
                    <Data t="1" v="22" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCount>
                <AttrEventPopulationCountByPortal>
                    <Data t="1" v="1" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCountByPortal>
                <AttrEventPopulationCountType>
                    <Data>
                        <EnumString t="3" v="PopulationCountTotal" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventPopulationCountType>
                <AttrEventPopulationDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[50.000000,100.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventPopulationDistribution>
                <AttrEventPopulationScheduleData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationScheduleData>
                <AttrEventStartTrigger>
                    <Data>
                        <CompareType t="3" v="CompareEqual" />
                        <CooldownSeconds t="1" v="0" />
                        <TimeReference>
                            <GlobalID t="3" v="00000000-0000-0000-0000-000000000000" />
                            <TimeInSeconds t="3" v="00:00:02" />
                            <TimeType t="3" v="TimeAbsolute" />
                        </TimeReference>
                        <TriggerType t="3" v="TriggerTimeAbsolute" />
                    </Data>
                    <Type t="3" v="DataTypeTrigger" />
                </AttrEventStartTrigger>
                <AttrEventWeightedDestinations>
                    <Data>
                        <GlobalIDs t="3" v="[8e076e9a-967e-4796-82db-83f6154b8921]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedDestinations>
                <AttrEventWeightedOrigins>
                    <Data>
                        <GlobalIDs t="3" v="[f7ba83a6-4809-4a23-a464-490d54cefe3d]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedOrigins>
                <AttrObjectColor>
                    <Data t="2" v="[1.000000,0.500000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
            </Attributes>
            <GlobalID t="3" v="d7b4f957-46a9-48a2-be07-c2e9d1ccedfc" />
            <ID t="1" v="11" />
            <Name t="3" v="Q2_South_East_to_West" />
            <ObjectSubType t="3" v="EventJourney" />
            <ObjectType t="3" v="Event" />
        </Q2_South_East_to_West>
        <Q3_StationExit1_Up_to_NorthWest>
            <Attributes>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrEventBirthAction>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrEventBirthAction>
                <AttrEventBirthProfile>
                    <Data t="3" v="9a3bafb3-bf46-44e3-a185-245616aa4f26" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrEventBirthProfile>
                <AttrEventColorScheme>
                    <Data>
                        <FallbackData>
                            <Color t="2" v="[0.000000,0.000000,0.000000,0.000000]" />
                        </FallbackData>
                        <Rules />
                        <UseFallbackData t="0" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeTestColorScheme" />
                </AttrEventColorScheme>
                <AttrEventColorType>
                    <Data>
                        <EnumString t="3" v="EventColorObjectEqual" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventColorType>
                <AttrEventDemandType>
                    <Data>
                        <EnumString t="3" v="DemandInterval" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDemandType>
                <AttrEventDemandWeightData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventDemandWeightData>
                <AttrEventDestinationType>
                    <Data>
                        <EnumString t="3" v="DestinationAssigned" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDestinationType>
                <AttrEventDurationDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[60.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventDurationDistribution>
                <AttrEventPopulationByDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByDestination>
                <AttrEventPopulationByOrigin>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOrigin>
                <AttrEventPopulationByOriginDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOriginDestination>
                <AttrEventPopulationCount>
                    <Data t="1" v="18" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCount>
                <AttrEventPopulationCountByPortal>
                    <Data t="1" v="1" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCountByPortal>
                <AttrEventPopulationCountType>
                    <Data>
                        <EnumString t="3" v="PopulationCountTotal" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventPopulationCountType>
                <AttrEventPopulationDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[50.000000,100.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventPopulationDistribution>
                <AttrEventPopulationScheduleData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationScheduleData>
                <AttrEventStartTrigger>
                    <Data>
                        <CompareType t="3" v="CompareEqual" />
                        <CooldownSeconds t="1" v="0" />
                        <TimeReference>
                            <GlobalID t="3" v="00000000-0000-0000-0000-000000000000" />
                            <TimeInSeconds t="3" v="00:00:02" />
                            <TimeType t="3" v="TimeAbsolute" />
                        </TimeReference>
                        <TriggerType t="3" v="TriggerTimeAbsolute" />
                    </Data>
                    <Type t="3" v="DataTypeTrigger" />
                </AttrEventStartTrigger>
                <AttrEventWeightedDestinations>
                    <Data>
                        <GlobalIDs t="3" v="[11ca7232-2505-4307-b791-e52b4700f43d]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedDestinations>
                <AttrEventWeightedOrigins>
                    <Data>
                        <GlobalIDs t="3" v="[bdcd51e1-b13f-4bdd-92f8-a96231673e6d]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedOrigins>
                <AttrObjectColor>
                    <Data t="2" v="[1.000000,0.500000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
            </Attributes>
            <GlobalID t="3" v="21052fe4-c235-4515-b8cf-5ea173ba46a8" />
            <ID t="1" v="12" />
            <Name t="3" v="Q3_StationExit1_Up_to_NorthWest" />
            <ObjectSubType t="3" v="EventJourney" />
            <ObjectType t="3" v="Event" />
        </Q3_StationExit1_Up_to_NorthWest>
        <Q4_NorthWest_Down_to_SouthEast>
            <Attributes>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrEventBirthAction>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrEventBirthAction>
                <AttrEventBirthProfile>
                    <Data t="3" v="9a3bafb3-bf46-44e3-a185-245616aa4f26" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrEventBirthProfile>
                <AttrEventColorScheme>
                    <Data>
                        <FallbackData>
                            <Color t="2" v="[0.000000,0.000000,0.000000,0.000000]" />
                        </FallbackData>
                        <Rules />
                        <UseFallbackData t="0" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeTestColorScheme" />
                </AttrEventColorScheme>
                <AttrEventColorType>
                    <Data>
                        <EnumString t="3" v="EventColorObjectEqual" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventColorType>
                <AttrEventDemandType>
                    <Data>
                        <EnumString t="3" v="DemandInterval" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDemandType>
                <AttrEventDemandWeightData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventDemandWeightData>
                <AttrEventDestinationType>
                    <Data>
                        <EnumString t="3" v="DestinationAssigned" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDestinationType>
                <AttrEventDurationDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[60.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventDurationDistribution>
                <AttrEventPopulationByDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByDestination>
                <AttrEventPopulationByOrigin>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOrigin>
                <AttrEventPopulationByOriginDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOriginDestination>
                <AttrEventPopulationCount>
                    <Data t="1" v="18" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCount>
                <AttrEventPopulationCountByPortal>
                    <Data t="1" v="1" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCountByPortal>
                <AttrEventPopulationCountType>
                    <Data>
                        <EnumString t="3" v="PopulationCountTotal" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventPopulationCountType>
                <AttrEventPopulationDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[50.000000,100.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventPopulationDistribution>
                <AttrEventPopulationScheduleData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationScheduleData>
                <AttrEventStartTrigger>
                    <Data>
                        <CompareType t="3" v="CompareEqual" />
                        <CooldownSeconds t="1" v="0" />
                        <TimeReference>
                            <GlobalID t="3" v="00000000-0000-0000-0000-000000000000" />
                            <TimeInSeconds t="3" v="00:00:02" />
                            <TimeType t="3" v="TimeAbsolute" />
                        </TimeReference>
                        <TriggerType t="3" v="TriggerTimeAbsolute" />
                    </Data>
                    <Type t="3" v="DataTypeTrigger" />
                </AttrEventStartTrigger>
                <AttrEventWeightedDestinations>
                    <Data>
                        <GlobalIDs t="3" v="[f7ba83a6-4809-4a23-a464-490d54cefe3d]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedDestinations>
                <AttrEventWeightedOrigins>
                    <Data>
                        <GlobalIDs t="3" v="[11ca7232-2505-4307-b791-e52b4700f43d]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedOrigins>
                <AttrObjectColor>
                    <Data t="2" v="[1.000000,0.500000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
            </Attributes>
            <GlobalID t="3" v="f9884f3a-bd34-496b-a614-731593ed4370" />
            <ID t="1" v="13" />
            <Name t="3" v="Q4_NorthWest_Down_to_SouthEast" />
            <ObjectSubType t="3" v="EventJourney" />
            <ObjectType t="3" v="Event" />
        </Q4_NorthWest_Down_to_SouthEast>
        <Q5_North_West_to_East>
            <Attributes>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrEventBirthAction>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrEventBirthAction>
                <AttrEventBirthProfile>
                    <Data t="3" v="9a3bafb3-bf46-44e3-a185-245616aa4f26" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrEventBirthProfile>
                <AttrEventColorScheme>
                    <Data>
                        <FallbackData>
                            <Color t="2" v="[0.000000,0.000000,0.000000,0.000000]" />
                        </FallbackData>
                        <Rules />
                        <UseFallbackData t="0" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeTestColorScheme" />
                </AttrEventColorScheme>
                <AttrEventColorType>
                    <Data>
                        <EnumString t="3" v="EventColorObjectEqual" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventColorType>
                <AttrEventDemandType>
                    <Data>
                        <EnumString t="3" v="DemandInterval" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDemandType>
                <AttrEventDemandWeightData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventDemandWeightData>
                <AttrEventDestinationType>
                    <Data>
                        <EnumString t="3" v="DestinationAssigned" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDestinationType>
                <AttrEventDurationDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[60.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventDurationDistribution>
                <AttrEventPopulationByDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByDestination>
                <AttrEventPopulationByOrigin>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOrigin>
                <AttrEventPopulationByOriginDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOriginDestination>
                <AttrEventPopulationCount>
                    <Data t="1" v="18" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCount>
                <AttrEventPopulationCountByPortal>
                    <Data t="1" v="1" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCountByPortal>
                <AttrEventPopulationCountType>
                    <Data>
                        <EnumString t="3" v="PopulationCountTotal" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventPopulationCountType>
                <AttrEventPopulationDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[50.000000,100.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventPopulationDistribution>
                <AttrEventPopulationScheduleData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationScheduleData>
                <AttrEventStartTrigger>
                    <Data>
                        <CompareType t="3" v="CompareEqual" />
                        <CooldownSeconds t="1" v="0" />
                        <TimeReference>
                            <GlobalID t="3" v="00000000-0000-0000-0000-000000000000" />
                            <TimeInSeconds t="3" v="00:00:02" />
                            <TimeType t="3" v="TimeAbsolute" />
                        </TimeReference>
                        <TriggerType t="3" v="TriggerTimeAbsolute" />
                    </Data>
                    <Type t="3" v="DataTypeTrigger" />
                </AttrEventStartTrigger>
                <AttrEventWeightedDestinations>
                    <Data>
                        <GlobalIDs t="3" v="[fb44ffee-f0e5-467b-9349-b089426b6646]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedDestinations>
                <AttrEventWeightedOrigins>
                    <Data>
                        <GlobalIDs t="3" v="[11ca7232-2505-4307-b791-e52b4700f43d]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedOrigins>
                <AttrObjectColor>
                    <Data t="2" v="[1.000000,0.500000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
            </Attributes>
            <GlobalID t="3" v="9f92bd82-2a3c-4c15-8612-8c70854bc1e0" />
            <ID t="1" v="14" />
            <Name t="3" v="Q5_North_West_to_East" />
            <ObjectSubType t="3" v="EventJourney" />
            <ObjectType t="3" v="Event" />
        </Q5_North_West_to_East>
        <Q6_North_East_to_West>
            <Attributes>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrEventBirthAction>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrEventBirthAction>
                <AttrEventBirthProfile>
                    <Data t="3" v="9a3bafb3-bf46-44e3-a185-245616aa4f26" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrEventBirthProfile>
                <AttrEventColorScheme>
                    <Data>
                        <FallbackData>
                            <Color t="2" v="[0.000000,0.000000,0.000000,0.000000]" />
                        </FallbackData>
                        <Rules />
                        <UseFallbackData t="0" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeTestColorScheme" />
                </AttrEventColorScheme>
                <AttrEventColorType>
                    <Data>
                        <EnumString t="3" v="EventColorObjectEqual" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventColorType>
                <AttrEventDemandType>
                    <Data>
                        <EnumString t="3" v="DemandInterval" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDemandType>
                <AttrEventDemandWeightData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventDemandWeightData>
                <AttrEventDestinationType>
                    <Data>
                        <EnumString t="3" v="DestinationAssigned" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventDestinationType>
                <AttrEventDurationDistribution>
                    <Data>
                        
                        <Type t="3" v="Constant" />
                        <Values t="2" v="[60.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventDurationDistribution>
                <AttrEventPopulationByDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByDestination>
                <AttrEventPopulationByOrigin>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOrigin>
                <AttrEventPopulationByOriginDestination>
                    <Data t="2" v="[0.000000]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationByOriginDestination>
                <AttrEventPopulationCount>
                    <Data t="1" v="18" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCount>
                <AttrEventPopulationCountByPortal>
                    <Data t="1" v="1" />
                    <Type t="3" v="DataTypeInt" />
                </AttrEventPopulationCountByPortal>
                <AttrEventPopulationCountType>
                    <Data>
                        <EnumString t="3" v="PopulationCountTotal" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrEventPopulationCountType>
                <AttrEventPopulationDistribution>
                    <Data>
                        
                        <Type t="3" v="Uniform" />
                        <Values t="2" v="[50.000000,100.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeDistribution" />
                </AttrEventPopulationDistribution>
                <AttrEventPopulationScheduleData>
                    <Data t="2" v="[]" />
                    <Type t="3" v="DataTypeVectorDouble" />
                </AttrEventPopulationScheduleData>
                <AttrEventStartTrigger>
                    <Data>
                        <CompareType t="3" v="CompareEqual" />
                        <CooldownSeconds t="1" v="0" />
                        <TimeReference>
                            <GlobalID t="3" v="00000000-0000-0000-0000-000000000000" />
                            <TimeInSeconds t="3" v="00:00:02" />
                            <TimeType t="3" v="TimeAbsolute" />
                        </TimeReference>
                        <TriggerType t="3" v="TriggerTimeAbsolute" />
                    </Data>
                    <Type t="3" v="DataTypeTrigger" />
                </AttrEventStartTrigger>
                <AttrEventWeightedDestinations>
                    <Data>
                        <GlobalIDs t="3" v="[11ca7232-2505-4307-b791-e52b4700f43d]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedDestinations>
                <AttrEventWeightedOrigins>
                    <Data>
                        <GlobalIDs t="3" v="[fb44ffee-f0e5-467b-9349-b089426b6646]" />
                        <WeightedType t="3" v="WeightedNone" />
                        <Weights t="2" v="[0.000000]" />
                    </Data>
                    <Type t="3" v="DataTypeVectorWeightedGlobalID" />
                </AttrEventWeightedOrigins>
                <AttrObjectColor>
                    <Data t="2" v="[1.000000,0.500000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
            </Attributes>
            <GlobalID t="3" v="2d43bfd8-998b-41f2-b748-53011436e439" />
            <ID t="1" v="15" />
            <Name t="3" v="Q6_North_East_to_West" />
            <ObjectSubType t="3" v="EventJourney" />
            <ObjectType t="3" v="Event" />
        </Q6_North_East_to_West>
        <RW_camera_AlleySlope>
            <Attributes>
                <AttrBookmarkAgentAnimated>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkAgentAnimated>
                <AttrBookmarkAgentHideOnHiddenFloors>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkAgentHideOnHiddenFloors>
                <AttrBookmarkAgentShowCustomAvatars>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkAgentShowCustomAvatars>
                <AttrBookmarkApplyAgentAppearance>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyAgentAppearance>
                <AttrBookmarkApplyDecorationAppearance>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyDecorationAppearance>
                <AttrBookmarkApplyGeometryAppearance>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyGeometryAppearance>
                <AttrBookmarkApplyObjectAppearance>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyObjectAppearance>
                <AttrBookmarkApplyObjectVisibility>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyObjectVisibility>
                <AttrBookmarkApplyOverlayAppearance>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyOverlayAppearance>
                <AttrBookmarkApplySimulationTime>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplySimulationTime>
                <AttrBookmarkApplyViewpoint>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyViewpoint>
                <AttrBookmarkCameraObject>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrBookmarkCameraObject>
                <AttrBookmarkDecorationCordonDirection>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationCordonDirection>
                <AttrBookmarkDecorationDirectionArrow>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationDirectionArrow>
                <AttrBookmarkDecorationGate>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationGate>
                <AttrBookmarkDecorationGoalLine>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationGoalLine>
                <AttrBookmarkDecorationPortalStartAngle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationPortalStartAngle>
                <AttrBookmarkDecorationPriorityFlow>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationPriorityFlow>
                <AttrBookmarkDecorationServerEntryArrow>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationServerEntryArrow>
                <AttrBookmarkDecorationServerExitArrow>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationServerExitArrow>
                <AttrBookmarkGeometryShowDrawLayerTitles>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkGeometryShowDrawLayerTitles>
                <AttrBookmarkGeometryShowGeometryEdges>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkGeometryShowGeometryEdges>
                <AttrBookmarkGeometryShowSelectionHighlights>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkGeometryShowSelectionHighlights>
                <AttrBookmarkNotes>
                    <Data t="3" v="" />
                    <Type t="3" v="DataTypeString" />
                </AttrBookmarkNotes>
                <AttrBookmarkObjectRenderType>
                    <Data>
                        <EnumString t="3" v="ObjectRenderShaded" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrBookmarkObjectRenderType>
                <AttrBookmarkObjectVisibilityMode>
                    <Data>
                        <EnumString t="3" v="ObjectVisibilityModeShowAllExcept" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrBookmarkObjectVisibilityMode>
                <AttrBookmarkOverlayCurrentTime>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayCurrentTime>
                <AttrBookmarkOverlayFrameRate>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayFrameRate>
                <AttrBookmarkOverlayMapLegend>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayMapLegend>
                <AttrBookmarkOverlayMapTitle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayMapTitle>
                <AttrBookmarkOverlayReferenceAxis>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayReferenceAxis>
                <AttrBookmarkOverlaySelection>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlaySelection>
                <AttrBookmarkOverlayVisiblePopulation>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayVisiblePopulation>
                <AttrBookmarkSimulationTime>
                    <Data t="1" v="0" />
                    <Type t="3" v="DataTypeInt" />
                </AttrBookmarkSimulationTime>
                <AttrBookmarkViewpoint>
                    <Data>
                        <CenterPoint t="2" v="[0.000000,3.400000,18.000000]" />
                        <EyePoint t="2" v="[-15.000000,23.000000,-31.000000]" />
                        <GeometryType t="3" v="Viewpoint" />
                        <Magnification t="2" v="1.000000" />
                        <UpDirection t="2" v="[0.104570,0.934012,0.341594]" />
                        <VerticalFov t="2" v="31.000000" />
                        <ViewpointType t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeViewpoint" />
                </AttrBookmarkViewpoint>
                <AttrBookmarkVisibilityObjects>
                    <Data t="3" v="[]" />
                    <Type t="3" v="DataTypeVectorGlobalID" />
                </AttrBookmarkVisibilityObjects>
                <AttrCameraObjectViewpointPreset>
                    <Data>
                        <EnumString t="3" v="PresetPerspective" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrCameraObjectViewpointPreset>
                <AttrObjectColor>
                    <Data t="2" v="[0.490196,0.784314,0.490196,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
            </Attributes>
            <GlobalID t="3" v="65d20443-aae6-467d-9685-3c4715b8790a" />
            <ID t="1" v="24" />
            <Name t="3" v="RW_camera_AlleySlope" />
            <ObjectSubType t="3" v="Bookmark" />
            <ObjectType t="3" v="Bookmark" />
        </RW_camera_AlleySlope>
        <RW_camera_PlanNorthUp>
            <Attributes>
                <AttrBookmarkAgentAnimated>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkAgentAnimated>
                <AttrBookmarkAgentHideOnHiddenFloors>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkAgentHideOnHiddenFloors>
                <AttrBookmarkAgentShowCustomAvatars>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkAgentShowCustomAvatars>
                <AttrBookmarkApplyAgentAppearance>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyAgentAppearance>
                <AttrBookmarkApplyDecorationAppearance>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyDecorationAppearance>
                <AttrBookmarkApplyGeometryAppearance>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyGeometryAppearance>
                <AttrBookmarkApplyObjectAppearance>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyObjectAppearance>
                <AttrBookmarkApplyObjectVisibility>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyObjectVisibility>
                <AttrBookmarkApplyOverlayAppearance>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyOverlayAppearance>
                <AttrBookmarkApplySimulationTime>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplySimulationTime>
                <AttrBookmarkApplyViewpoint>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyViewpoint>
                <AttrBookmarkCameraObject>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrBookmarkCameraObject>
                <AttrBookmarkDecorationCordonDirection>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationCordonDirection>
                <AttrBookmarkDecorationDirectionArrow>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationDirectionArrow>
                <AttrBookmarkDecorationGate>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationGate>
                <AttrBookmarkDecorationGoalLine>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationGoalLine>
                <AttrBookmarkDecorationPortalStartAngle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationPortalStartAngle>
                <AttrBookmarkDecorationPriorityFlow>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationPriorityFlow>
                <AttrBookmarkDecorationServerEntryArrow>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationServerEntryArrow>
                <AttrBookmarkDecorationServerExitArrow>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationServerExitArrow>
                <AttrBookmarkGeometryShowDrawLayerTitles>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkGeometryShowDrawLayerTitles>
                <AttrBookmarkGeometryShowGeometryEdges>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkGeometryShowGeometryEdges>
                <AttrBookmarkGeometryShowSelectionHighlights>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkGeometryShowSelectionHighlights>
                <AttrBookmarkNotes>
                    <Data t="3" v="" />
                    <Type t="3" v="DataTypeString" />
                </AttrBookmarkNotes>
                <AttrBookmarkObjectRenderType>
                    <Data>
                        <EnumString t="3" v="ObjectRenderShaded" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrBookmarkObjectRenderType>
                <AttrBookmarkObjectVisibilityMode>
                    <Data>
                        <EnumString t="3" v="ObjectVisibilityModeShowAllExcept" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrBookmarkObjectVisibilityMode>
                <AttrBookmarkOverlayCurrentTime>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayCurrentTime>
                <AttrBookmarkOverlayFrameRate>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayFrameRate>
                <AttrBookmarkOverlayMapLegend>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayMapLegend>
                <AttrBookmarkOverlayMapTitle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayMapTitle>
                <AttrBookmarkOverlayReferenceAxis>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayReferenceAxis>
                <AttrBookmarkOverlaySelection>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlaySelection>
                <AttrBookmarkOverlayVisiblePopulation>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayVisiblePopulation>
                <AttrBookmarkSimulationTime>
                    <Data t="1" v="0" />
                    <Type t="3" v="DataTypeInt" />
                </AttrBookmarkSimulationTime>
                <AttrBookmarkViewpoint>
                    <Data>
                        <CenterPoint t="2" v="[0.000000,0.000000,15.500000]" />
                        <EyePoint t="2" v="[0.000000,125.000000,15.500000]" />
                        <GeometryType t="3" v="Viewpoint" />
                        <Magnification t="2" v="1.000000" />
                        <UpDirection t="2" v="[0.000000,-0.000000,1.000000]" />
                        <VerticalFov t="2" v="30.000000" />
                        <ViewpointType t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeViewpoint" />
                </AttrBookmarkViewpoint>
                <AttrBookmarkVisibilityObjects>
                    <Data t="3" v="[]" />
                    <Type t="3" v="DataTypeVectorGlobalID" />
                </AttrBookmarkVisibilityObjects>
                <AttrCameraObjectViewpointPreset>
                    <Data>
                        <EnumString t="3" v="PresetPerspective" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrCameraObjectViewpointPreset>
                <AttrObjectColor>
                    <Data t="2" v="[0.490196,0.784314,0.490196,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
            </Attributes>
            <GlobalID t="3" v="0ff93427-ef2e-4e33-9775-819604140b21" />
            <ID t="1" v="25" />
            <Name t="3" v="RW_camera_PlanNorthUp" />
            <ObjectSubType t="3" v="Bookmark" />
            <ObjectType t="3" v="Bookmark" />
        </RW_camera_PlanNorthUp>
        <RW_camera_StreetNetwork>
            <Attributes>
                <AttrBookmarkAgentAnimated>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkAgentAnimated>
                <AttrBookmarkAgentHideOnHiddenFloors>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkAgentHideOnHiddenFloors>
                <AttrBookmarkAgentShowCustomAvatars>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkAgentShowCustomAvatars>
                <AttrBookmarkApplyAgentAppearance>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyAgentAppearance>
                <AttrBookmarkApplyDecorationAppearance>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyDecorationAppearance>
                <AttrBookmarkApplyGeometryAppearance>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyGeometryAppearance>
                <AttrBookmarkApplyObjectAppearance>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyObjectAppearance>
                <AttrBookmarkApplyObjectVisibility>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyObjectVisibility>
                <AttrBookmarkApplyOverlayAppearance>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyOverlayAppearance>
                <AttrBookmarkApplySimulationTime>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplySimulationTime>
                <AttrBookmarkApplyViewpoint>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkApplyViewpoint>
                <AttrBookmarkCameraObject>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrBookmarkCameraObject>
                <AttrBookmarkDecorationCordonDirection>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationCordonDirection>
                <AttrBookmarkDecorationDirectionArrow>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationDirectionArrow>
                <AttrBookmarkDecorationGate>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationGate>
                <AttrBookmarkDecorationGoalLine>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationGoalLine>
                <AttrBookmarkDecorationPortalStartAngle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationPortalStartAngle>
                <AttrBookmarkDecorationPriorityFlow>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationPriorityFlow>
                <AttrBookmarkDecorationServerEntryArrow>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationServerEntryArrow>
                <AttrBookmarkDecorationServerExitArrow>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkDecorationServerExitArrow>
                <AttrBookmarkGeometryShowDrawLayerTitles>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkGeometryShowDrawLayerTitles>
                <AttrBookmarkGeometryShowGeometryEdges>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkGeometryShowGeometryEdges>
                <AttrBookmarkGeometryShowSelectionHighlights>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkGeometryShowSelectionHighlights>
                <AttrBookmarkNotes>
                    <Data t="3" v="" />
                    <Type t="3" v="DataTypeString" />
                </AttrBookmarkNotes>
                <AttrBookmarkObjectRenderType>
                    <Data>
                        <EnumString t="3" v="ObjectRenderShaded" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrBookmarkObjectRenderType>
                <AttrBookmarkObjectVisibilityMode>
                    <Data>
                        <EnumString t="3" v="ObjectVisibilityModeShowAllExcept" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrBookmarkObjectVisibilityMode>
                <AttrBookmarkOverlayCurrentTime>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayCurrentTime>
                <AttrBookmarkOverlayFrameRate>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayFrameRate>
                <AttrBookmarkOverlayMapLegend>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayMapLegend>
                <AttrBookmarkOverlayMapTitle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayMapTitle>
                <AttrBookmarkOverlayReferenceAxis>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayReferenceAxis>
                <AttrBookmarkOverlaySelection>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlaySelection>
                <AttrBookmarkOverlayVisiblePopulation>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrBookmarkOverlayVisiblePopulation>
                <AttrBookmarkSimulationTime>
                    <Data t="1" v="0" />
                    <Type t="3" v="DataTypeInt" />
                </AttrBookmarkSimulationTime>
                <AttrBookmarkViewpoint>
                    <Data>
                        <CenterPoint t="2" v="[0.000000,3.000000,15.000000]" />
                        <EyePoint t="2" v="[-51.000000,63.000000,-81.000000]" />
                        <GeometryType t="3" v="Viewpoint" />
                        <Magnification t="2" v="1.000000" />
                        <UpDirection t="2" v="[0.226709,0.875495,0.426745]" />
                        <VerticalFov t="2" v="33.000000" />
                        <ViewpointType t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeViewpoint" />
                </AttrBookmarkViewpoint>
                <AttrBookmarkVisibilityObjects>
                    <Data t="3" v="[]" />
                    <Type t="3" v="DataTypeVectorGlobalID" />
                </AttrBookmarkVisibilityObjects>
                <AttrCameraObjectViewpointPreset>
                    <Data>
                        <EnumString t="3" v="PresetPerspective" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrCameraObjectViewpointPreset>
                <AttrObjectColor>
                    <Data t="2" v="[0.490196,0.784314,0.490196,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
            </Attributes>
            <GlobalID t="3" v="46f8fd37-ee7b-4e21-8149-020d83589aaa" />
            <ID t="1" v="23" />
            <Name t="3" v="RW_camera_StreetNetwork" />
            <ObjectSubType t="3" v="Bookmark" />
            <ObjectType t="3" v="Bookmark" />
        </RW_camera_StreetNetwork>
        <SouthEast>
            <Attributes>
                <AttrDrawFlagGoalLine>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawFlagGoalLine>
                <AttrDrawStartAngle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawStartAngle>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrNetworkActorDistanceCost>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrNetworkActorDistanceCost>
                <AttrObjectColor>
                    <Data t="2" v="[0.000000,0.533000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrPortalActionEnter>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrPortalActionEnter>
                <AttrPortalActionWaypoint>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrPortalActionWaypoint>
                <AttrPortalDistribution>
                    <Data>
                        <EnumString t="3" v="DistributionAlongLine" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrPortalDistribution>
                <AttrPortalNetworkBehavior>
                    <Data>
                        <EnumString t="3" v="NetworkBehaviorEntranceAndWaypoint" />
                        <EnumValue t="1" v="2" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrPortalNetworkBehavior>
                <AttrPortalSpawnAngleDegrees>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrPortalSpawnAngleDegrees>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Attributes>
                    <AttrPortalGoalEdgeIndices>
                        <Data t="1" v="[0,4]" />
                        <Type t="3" v="DataTypeVectorInt" />
                    </AttrPortalGoalEdgeIndices>
                    <AttrPortalGoalPointPositions>
                        <Data t="2" v="[46.800000,0.010000,-7.500000,49.200000,0.010000,-7.500000]" />
                        <Type t="3" v="DataTypeVectorDouble" />
                    </AttrPortalGoalPointPositions>
                </Attributes>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,2,1,0,3,2]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[46.600000,0.000000,-6.250000,46.600000,0.000000,-8.750000,49.400000,0.000000,-8.750000,49.400000,0.000000,-6.250000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="f7ba83a6-4809-4a23-a464-490d54cefe3d" />
            <ID t="1" v="6" />
            <Name t="3" v="SouthEast" />
            <ObjectSubType t="3" v="PortalActor" />
            <ObjectType t="3" v="Actor" />
        </SouthEast>
        <SouthWest>
            <Attributes>
                <AttrDrawFlagGoalLine>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawFlagGoalLine>
                <AttrDrawStartAngle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawStartAngle>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrNetworkActorDistanceCost>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrNetworkActorDistanceCost>
                <AttrObjectColor>
                    <Data t="2" v="[0.000000,0.533000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrPortalActionEnter>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrPortalActionEnter>
                <AttrPortalActionWaypoint>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrPortalActionWaypoint>
                <AttrPortalDistribution>
                    <Data>
                        <EnumString t="3" v="DistributionAlongLine" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrPortalDistribution>
                <AttrPortalNetworkBehavior>
                    <Data>
                        <EnumString t="3" v="NetworkBehaviorEntranceAndWaypoint" />
                        <EnumValue t="1" v="2" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrPortalNetworkBehavior>
                <AttrPortalSpawnAngleDegrees>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrPortalSpawnAngleDegrees>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Attributes>
                    <AttrPortalGoalEdgeIndices>
                        <Data t="1" v="[0,4]" />
                        <Type t="3" v="DataTypeVectorInt" />
                    </AttrPortalGoalEdgeIndices>
                    <AttrPortalGoalPointPositions>
                        <Data t="2" v="[-49.200000,0.010000,-7.500000,-46.800000,0.010000,-7.500000]" />
                        <Type t="3" v="DataTypeVectorDouble" />
                    </AttrPortalGoalPointPositions>
                </Attributes>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,2,1,0,3,2]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[-49.400000,0.000000,-6.250000,-49.400000,0.000000,-8.750000,-46.600000,0.000000,-8.750000,-46.600000,0.000000,-6.250000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="8e076e9a-967e-4796-82db-83f6154b8921" />
            <ID t="1" v="5" />
            <Name t="3" v="SouthWest" />
            <ObjectSubType t="3" v="PortalActor" />
            <ObjectType t="3" v="Actor" />
        </SouthWest>
        <StationExit1>
            <Attributes>
                <AttrDrawFlagGoalLine>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawFlagGoalLine>
                <AttrDrawStartAngle>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrDrawStartAngle>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrNetworkActorDistanceCost>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrNetworkActorDistanceCost>
                <AttrObjectColor>
                    <Data t="2" v="[0.000000,0.533000,0.000000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrPortalActionEnter>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrPortalActionEnter>
                <AttrPortalActionWaypoint>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrPortalActionWaypoint>
                <AttrPortalDistribution>
                    <Data>
                        <EnumString t="3" v="DistributionAlongLine" />
                        <EnumValue t="1" v="0" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrPortalDistribution>
                <AttrPortalNetworkBehavior>
                    <Data>
                        <EnumString t="3" v="NetworkBehaviorEntranceAndWaypoint" />
                        <EnumValue t="1" v="2" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrPortalNetworkBehavior>
                <AttrPortalSpawnAngleDegrees>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrPortalSpawnAngleDegrees>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Attributes>
                    <AttrPortalGoalEdgeIndices>
                        <Data t="1" v="[0,4]" />
                        <Type t="3" v="DataTypeVectorInt" />
                    </AttrPortalGoalEdgeIndices>
                    <AttrPortalGoalPointPositions>
                        <Data t="2" v="[20.800000,0.010000,-8.300000,23.200000,0.010000,-8.300000]" />
                        <Type t="3" v="DataTypeVectorDouble" />
                    </AttrPortalGoalPointPositions>
                </Attributes>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,2,1,0,3,2]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[20.600000,0.000000,-7.050000,20.600000,0.000000,-9.550000,23.400000,0.000000,-9.550000,23.400000,0.000000,-7.050000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="bdcd51e1-b13f-4bdd-92f8-a96231673e6d" />
            <ID t="1" v="7" />
            <Name t="3" v="StationExit1" />
            <ObjectSubType t="3" v="PortalActor" />
            <ObjectType t="3" v="Actor" />
        </StationExit1>
        <WestSideLowRiseMid>
            <Attributes>
                <AttrObjectColor>
                    <Data t="2" v="[0.580000,0.630000,0.650000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,1,5,0,2,1,0,4,6,0,5,4,0,6,2,1,2,3,1,3,5,2,3,7,2,7,6,3,7,5,4,5,7,4,7,6]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[-23.000000,1.200000,13.120000,-23.000000,1.200000,27.500000,-23.000000,8.000000,13.120000,-23.000000,8.000000,27.500000,-2.650000,1.200000,13.120000,-2.650000,1.200000,27.500000,-2.650000,8.000000,13.120000,-2.650000,8.000000,27.500000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="caabe35d-600d-4a85-b837-18f9ff7896da" />
            <ID t="1" v="18" />
            <Name t="3" v="WestSideLowRiseMid" />
            <ObjectSubType t="3" v="VisOnlyActor" />
            <ObjectType t="3" v="Actor" />
        </WestSideLowRiseMid>
        <WestSideLowRiseNorth>
            <Attributes>
                <AttrObjectColor>
                    <Data t="2" v="[0.600000,0.650000,0.650000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,1,5,0,2,1,0,4,6,0,5,4,0,6,2,1,2,3,1,3,5,2,3,7,2,7,6,3,7,5,4,5,7,4,7,6]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[-21.000000,3.500000,27.620000,-21.000000,3.500000,39.700000,-21.000000,9.000000,27.620000,-21.000000,9.000000,39.700000,-2.650000,3.500000,27.620000,-2.650000,3.500000,39.700000,-2.650000,9.000000,27.620000,-2.650000,9.000000,39.700000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="b034bfe4-f374-4a65-8d8a-2460cc5c2302" />
            <ID t="1" v="19" />
            <Name t="3" v="WestSideLowRiseNorth" />
            <ObjectSubType t="3" v="VisOnlyActor" />
            <ObjectType t="3" v="Actor" />
        </WestSideLowRiseNorth>
        <WestSideLowRiseSouth>
            <Attributes>
                <AttrObjectColor>
                    <Data t="2" v="[0.550000,0.600000,0.620000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,1,5,0,2,1,0,4,6,0,5,4,0,6,2,1,2,3,1,3,5,2,3,7,2,7,6,3,7,5,4,5,7,4,7,6]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[-24.000000,-0.150000,0.250000,-24.000000,-0.150000,13.000000,-24.000000,6.200000,0.250000,-24.000000,6.200000,13.000000,-2.650000,-0.150000,0.250000,-2.650000,-0.150000,13.000000,-2.650000,6.200000,0.250000,-2.650000,6.200000,13.000000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="1d97c6ac-3462-4e9d-b323-f7aa4ec27ae6" />
            <ID t="1" v="17" />
            <Name t="3" v="WestSideLowRiseSouth" />
            <ObjectSubType t="3" v="VisOnlyActor" />
            <ObjectType t="3" v="Actor" />
        </WestSideLowRiseSouth>
        <WorldFoodStreetFrontages>
            <Attributes>
                <AttrObjectColor>
                    <Data t="2" v="[0.640000,0.650000,0.590000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrVisible>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
            </Attributes>
            <Body>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,1,5,0,2,1,0,4,6,0,5,4,0,6,2,1,2,3,1,3,5,2,3,7,2,7,6,3,7,5,4,5,7,4,7,6]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[-39.000000,6.135378,46.200000,-39.000000,6.135378,52.000000,-39.000000,10.935378,46.200000,-39.000000,10.935378,52.000000,39.000000,6.135378,46.200000,39.000000,6.135378,52.000000,39.000000,10.935378,46.200000,39.000000,10.935378,52.000000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="f4af915d-fa33-46ea-a1c7-21fc057e0d11" />
            <ID t="1" v="20" />
            <Name t="3" v="WorldFoodStreetFrontages" />
            <ObjectSubType t="3" v="VisOnlyActor" />
            <ObjectType t="3" v="Actor" />
        </WorldFoodStreetFrontages>
        <WorldFoodStreetNorth>
            <Attributes>
                <AttrEnabled>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrEnabled>
                <AttrNetworkActorDistanceCost>
                    <Data t="2" v="0.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrNetworkActorDistanceCost>
                <AttrNetworkMemberActionEnter>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrNetworkMemberActionEnter>
                <AttrNetworkMemberActionExit>
                    <Data>
                        <ActionType t="3" v="ActionNone" />
                    </Data>
                    <Type t="3" v="DataTypeAction" />
                </AttrNetworkMemberActionExit>
                <AttrNetworkZonesAsPrimaryMember>
                    <Data t="3" v="[]" />
                    <Type t="3" v="DataTypeSetGlobalID" />
                </AttrNetworkZonesAsPrimaryMember>
                <AttrObjectColor>
                    <Data t="2" v="[0.570000,0.630000,0.530000,1.000000]" />
                    <Type t="3" v="DataTypeColor" />
                </AttrObjectColor>
                <AttrSceneObjectTransformGroup>
                    <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                    <Type t="3" v="DataTypeGlobalID" />
                </AttrSceneObjectTransformGroup>
                <AttrSurfaceMapResolution>
                    <Data>
                        <EnumString t="3" v="SurfaceMapResolution10cm" />
                        <EnumValue t="1" v="2" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrSurfaceMapResolution>
                <AttrVisible>
                    <Data t="0" v="1" />
                    <Type t="3" v="DataTypeBool" />
                </AttrVisible>
                <AttrWalkableActorIsIgnoreBarrieres>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorIsIgnoreBarrieres>
                <AttrWalkableActorIsIgnoreNeighbors>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorIsIgnoreNeighbors>
                <AttrWalkableActorIsVirtual>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorIsVirtual>
                <AttrWalkableActorLocalAgentRadius>
                    <Data t="2" v="0.250000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrWalkableActorLocalAgentRadius>
                <AttrWalkableActorLocalAgentRadiusEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalAgentRadiusEnabled>
                <AttrWalkableActorLocalDirectionBias>
                    <Data>
                        <EnumString t="3" v="DirectionBiasRightStrong" />
                        <EnumValue t="1" v="4" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrWalkableActorLocalDirectionBias>
                <AttrWalkableActorLocalDirectionBiasEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalDirectionBiasEnabled>
                <AttrWalkableActorLocalMaxSpeedEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalMaxSpeedEnabled>
                <AttrWalkableActorLocalMaxSpeedFlat>
                    <Data t="2" v="1.000000" />
                    <Type t="3" v="DataTypeDouble" />
                </AttrWalkableActorLocalMaxSpeedFlat>
                <AttrWalkableActorLocalMovementStandard>
                    <Data>
                        <EnumString t="3" v="MovementStandardFruin" />
                        <EnumValue t="1" v="1" />
                    </Data>
                    <Type t="3" v="DataTypeEnum" />
                </AttrWalkableActorLocalMovementStandard>
                <AttrWalkableActorLocalMovementStandardEnabled>
                    <Data t="0" v="0" />
                    <Type t="3" v="DataTypeBool" />
                </AttrWalkableActorLocalMovementStandardEnabled>
            </Attributes>
            <Body>
                <Geometry>
                    <Geometry0>
                        <Faces t="1" v="[0,2,1,0,3,2]" />
                        <GeometryType t="3" v="MeshGeometry" />
                        <Vertices t="2" v="[-52.000000,6.335378,46.000000,-52.000000,6.335378,40.000000,52.000000,6.335378,40.000000,52.000000,6.335378,46.000000]" />
                    </Geometry0>
                </Geometry>
            </Body>
            <GlobalID t="3" v="ba8f6015-f3ae-40ea-bb82-8415b23d1824" />
            <ID t="1" v="2" />
            <Name t="3" v="WorldFoodStreetNorth" />
            <ObjectSubType t="3" v="FloorActor" />
            <ObjectType t="3" v="Actor" />
        </WorldFoodStreetNorth>
    </Objects>
    <Settings>
        <Attributes>
            <AttrSettingsDebugFolder>
                <Data t="3" v="debug" />
                <Type t="3" v="DataTypeString" />
            </AttrSettingsDebugFolder>
            <AttrSettingsDefaultBookmark>
                <Data t="3" v="00000000-0000-0000-0000-000000000000" />
                <Type t="3" v="DataTypeGlobalID" />
            </AttrSettingsDefaultBookmark>
            <AttrSettingsDumpCostTrees>
                <Data t="0" v="0" />
                <Type t="3" v="DataTypeBool" />
            </AttrSettingsDumpCostTrees>
            <AttrSettingsDumpSurfaceMaps>
                <Data t="0" v="0" />
                <Type t="3" v="DataTypeBool" />
            </AttrSettingsDumpSurfaceMaps>
            <AttrSettingsFileName>
                <Data t="3" v="itaewon_2022.mm" />
                <Type t="3" v="DataTypeString" />
            </AttrSettingsFileName>
            <AttrSettingsFrameRate>
                <Data t="1" v="5" />
                <Type t="3" v="DataTypeInt" />
            </AttrSettingsFrameRate>
            <AttrSettingsPopulationMultiplier>
                <Data t="2" v="1.000000" />
                <Type t="3" v="DataTypeDouble" />
            </AttrSettingsPopulationMultiplier>
            <AttrSettingsProjectOrigin>
                <Data t="2" v="[0.000000,0.000000,0.000000]" />
                <Type t="3" v="DataTypeVec3" />
            </AttrSettingsProjectOrigin>
            <AttrSettingsProjectOriginEnabled>
                <Data t="0" v="0" />
                <Type t="3" v="DataTypeBool" />
            </AttrSettingsProjectOriginEnabled>
            <AttrSettingsRandomSeed>
                <Data t="1" v="20221029" />
                <Type t="3" v="DataTypeInt" />
            </AttrSettingsRandomSeed>
            <AttrSettingsSimTimeRange>
                <Data>
                    <BoundedEndTime t="3" v="00:04:00" />
                    <BoundedStartTime t="3" v="00:00:00" />
                    <TimeRangeType t="3" v="TimeRangeBounded" />
                </Data>
                <Type t="3" v="DataTypeTimeRange" />
            </AttrSettingsSimTimeRange>
            <AttrSettingsWorkingPath>
                <Data t="3" v="." />
                <Type t="3" v="DataTypeString" />
            </AttrSettingsWorkingPath>
            <AttrSettingsXSIExportVersion>
                <Data t="3" v="" />
                <Type t="3" v="DataTypeString" />
            </AttrSettingsXSIExportVersion>
        </Attributes>
    </Settings>
</DataRoot>