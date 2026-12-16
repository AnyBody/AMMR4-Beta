# Restructure progress

One-time migration of application models to the standard layout. Update the status when a model is done
(`todo` → `in progress` → `done`), and add notes for anything left unresolved. `done (review)` models were
restructured before the `restructure-application-model` skill existed and should be checked against it.

Regenerate the list (e.g. after adding models) by scanning `Application/**/*.main.any`; keep existing statuses.

| Main file | Status | Notes |
| --- | --- | --- |
| `Application/Beta/AAUCow/AAUCow.main.any` | todo | |
| `Application/Beta/IndexFinger_JohnWu/IndexFinger_JohnWu.Main.any` | todo | |
| `Application/Beta/Plug-in-gait_Simple_DetailedFoot_GM/LowerExtremity.main.any` | todo | |
| `Application/Beta/TKA-KneeBendDemo/TKA-KneeBendDemo.Main.any` | todo | |
| `Application/Beta/UlmRatHindlimbModel/UlmRatHindLimbModel_Split.Main.any` | todo | |
| `Application/Beta/UlmRatHindlimbModel/UlmRatHindLimbModel.Main.any` | todo | |
| `Application/Examples/AirlinePassenger/AirlinePassenger.main.any` | done (review) | |
| `Application/Examples/ArmCurl/ArmCurl.Main.any` | todo | |
| `Application/Examples/BenchPress/BenchPress.Main.any` | todo | |
| `Application/Examples/BikeModel/BikeModel-FullBody.main.any` | todo | |
| `Application/Examples/BikeModel/BikeModel-LowerBody.main.any` | todo | |
| `Application/Examples/BikeModel2D/BikeModel2D.main.any` | todo | |
| `Application/Examples/BikeSpring/BikeModel.main.any` | todo | |
| `Application/Examples/BoxLiftFromGround/BoxLift.Main.any` | todo | |
| `Application/Examples/CrossTrainer/CrossTrainer.main.any` | todo | |
| `Application/Examples/CrossTrainer/Input/FitnessMachine.main.any` | todo | |
| `Application/Examples/DeadLift/DeadLift.Main.any` | todo | |
| `Application/Examples/DeadLiftFromTable/DeadLift.Main.any` | todo | |
| `Application/Examples/ExoskeletonConcept/ExoConcept_BoxLift.main.any` | todo | |
| `Application/Examples/ExoskeletonTrunk/ExoConceptTrunk_BoxLift.main.any` | todo | |
| `Application/Examples/FacetJointModel/FacetJointModel.main.any` | todo | |
| `Application/Examples/FemoralTorsion/StandingModel.Main.any` | todo | |
| `Application/Examples/FreePosture/FreePostureFullBodyMove.Main.any` | todo | |
| `Application/Examples/FreePosture/FreePostureFullBodyShoulderRhythmMove.Main.any` | todo | |
| `Application/Examples/FreePosture/FreePostureFullBodyShoulderRhythmStatic.Main.any` | todo | |
| `Application/Examples/FreePosture/FreePostureFullBodyStatic.Main.any` | todo | |
| `Application/Examples/JumpingJack/JumpingJack.main.any` | todo | |
| `Application/Examples/KneeForcesExample/Knee_force_example.main.any` | todo | |
| `Application/Examples/LegPressMachine/LegPressMachine.main.any` | todo | |
| `Application/Examples/MaxForceNeckModel/MaxForceNeckModel.main.any` | todo | |
| `Application/Examples/PedalDemo/PedalDemo.Main.any` | todo | |
| `Application/Examples/PedalDemoConditional/PedalDemoConditional.Main.any` | todo | |
| `Application/Examples/PushUp/PushUp.main.any` | todo | |
| `Application/Examples/SeatedHuman/SeatedHuman.main.any` | todo | |
| `Application/Examples/SeatedHumanFullWithNeck/SeatedHumanFullWithNeck.main.any` | todo | |
| `Application/Examples/ShoulderBag/ShoulderBag.Main.any` | todo | |
| `Application/Examples/SpineFixationWithForceDepKinematics/SpineFixationWithForceDependentKinematics.main.any` | todo | |
| `Application/Examples/Squat/Squat.main.any` | done (review) | |
| `Application/Examples/StandingLift/StandingLift.main.any` | todo | |
| `Application/Examples/StandingLift/StandingLiftFEA.main.any` | todo | |
| `Application/Examples/StandingModel/StandingModel.Main.any` | done | 2026-12-16. Foot placement and COM moved to `Parameters`; MaxMuscleActivity unchanged (0.156188). Docs page states the model is identical to the AMS template-generator model – check whether that still holds. |
| `Application/Examples/StandingModelScalingDisplay/StandingModelScalingDisplay.Main.any` | todo | |
| `Application/Examples/StandingPosturePredictionWithLoad/StandingPosturePrediction.main.any` | todo | |
| `Application/Examples/THA-KneeBendDemo/THA-KneeBendDemo.Main.any` | todo | |
| `Application/Examples/ThoracicModel/Thoracic.main.any` | todo | |
| `Application/Examples/WheelChairRancho/WheelChairRancho.Main.any` | todo | |
| `Application/Examples/WheelTurn/WheelTurn.Main.any` | todo | |
| `Application/MocapExamples/Plug-in-gait_FlexibleThorax/FullBody.main.any` | todo | |
| `Application/MocapExamples/Plug-in-gait_Simple/FullBody_GRFPrediction.main.any` | todo | |
| `Application/MocapExamples/Plug-in-gait_Simple/FullBody.main.any` | todo | |
| `Application/MocapExamples/Plug-in-gait_Simple/LowerExtremity_ToeFlexion.main.any` | todo | |
| `Application/MocapExamples/Plug-in-gait_Simple/LowerExtremity.main.any` | todo | |
| `Application/MocapExamples/SpecialFeatures/BVH_Xsens_ToeFlexion.main.any` | todo | |
| `Application/MocapExamples/SpecialFeatures/ExternalDesVars.main.any` | todo | |
| `Application/MocapExamples/SpecialFeatures/ForcePlateSurfaceOffset.main.any` | todo | |
| `Application/MocapExamples/SpecialFeatures/GaitCycleNormalization.main.any` | todo | |
| `Application/MocapExamples/SpecialFeatures/IndividualMarkerCutoffFrequency.main.any` | todo | |
| `Application/MocapExamples/SpecialFeatures/MarkerWeightsExample.main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/BaseModel/Mandible.Main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/Trials/ChewingClockwisePref0001/AnalysisFDK.main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/Trials/ChewingClockwisePref0001/AnalysisPlanar.main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/Trials/OpenHalfClose0001/AnalysisFDK.main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/Trials/OpenHalfClose0001/AnalysisPlanar.main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/Trials/OpenHalfClose0002/AnalysisFDK.main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/Trials/OpenHalfClose0002/AnalysisPlanar.main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/Trials/Protrusion0001/AnalysisFDK.main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/Trials/Protrusion0001/AnalysisPlanar.main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/Trials/SideToSide0001/AnalysisFDK.main.any` | todo | |
| `Application/Validation/AalborgMandibleValidation/Trials/SideToSide0001/AnalysisPlanar.main.any` | todo | |
| `Application/Validation/BergmannGH/BergmannGH.Main.any` | todo | |
| `Application/Validation/EvaluateJointStrength/EvaluateJointStrength.main.any` | todo | |
| `Application/Validation/EvaluateMaxExternalLoading/EvalMaxLoad.main.any` | todo | |
| `Application/Validation/EvaluateMomentArms/EvaluateMomentArms_IVJs.main.any` | todo | |
| `Application/Validation/EvaluateMomentArms/EvaluateMomentArms.main.any` | todo | |
| `Application/Validation/FlexibleThorax/DiscPressure/WilkeSpinalDiscPressure/SpinePressureLyingOnBack/SpinePressureLyingOnBack.main.any` | todo | |
| `Application/Validation/FlexibleThorax/DiscPressure/WilkeSpinalDiscPressure/SpinePressureSeatingRelaxed/SpinePressureSeatingRelaxed.main.any` | todo | |
| `Application/Validation/FlexibleThorax/DiscPressure/WilkeSpinalDiscPressure/SpinePressureSeatingStraitNoSupport/SpinePressureSeatingStraitNoSupport.main.any` | todo | |
| `Application/Validation/FlexibleThorax/DiscPressure/WilkeSpinalDiscPressure/SpinePressureStanding/SpinePressureStanding.Main.any` | todo | |
| `Application/Validation/FlexibleThorax/DiscPressure/WilkeSpinalDiscPressure/SpinePressureStandingFlexed/SpinePressureStandingFlexed.Main.any` | todo | |
| `Application/Validation/FlexibleThorax/DiscPressure/WilkeSpinalDiscPressure/SpinePressureStandingLiftClose/SpinePressureStandingLiftClose.main.any` | todo | |
| `Application/Validation/FlexibleThorax/DiscPressure/WilkeSpinalDiscPressure/SpinePressureStandingLiftFlexed/SpinePressureStandingLiftFlexed.main.any` | todo | |
| `Application/Validation/FlexibleThorax/DiscPressure/WilkeSpinalDiscPressure/SpinePressureStandingLiftStretchedArms/SpinePressureStandingLiftStretchedArms.main.any` | todo | |
| `Application/Validation/GaitVaughan/GaitVaughan.main.any` | todo | |
| `Application/Validation/MandibleChewingAndClenching/MandibleChewingAndClenching.main.any` | todo | |
| `Application/Validation/WilkeSpinalDiscPressure/SpinePressureLyingOnBack/SpinePressureLyingOnBack.main.any` | todo | |
| `Application/Validation/WilkeSpinalDiscPressure/SpinePressureSeatingRelaxed/SpinePressureSeatingRelaxed.main.any` | todo | |
| `Application/Validation/WilkeSpinalDiscPressure/SpinePressureSeatingStraitNoSupport/SpinePressureSeatingStraitNoSupport.main.any` | todo | |
| `Application/Validation/WilkeSpinalDiscPressure/SpinePressureStanding/SpinePressureStanding.Main.any` | todo | |
| `Application/Validation/WilkeSpinalDiscPressure/SpinePressureStandingFlexed/SpinePressureStandingFlexed.Main.any` | todo | |
| `Application/Validation/WilkeSpinalDiscPressure/SpinePressureStandingLiftClose/SpinePressureStandingLiftClose.main.any` | todo | |
| `Application/Validation/WilkeSpinalDiscPressure/SpinePressureStandingLiftFlexed/SpinePressureStandingLiftFlexed.main.any` | todo | |
| `Application/Validation/WilkeSpinalDiscPressure/SpinePressureStandingLiftStretchedArms/SpinePressureStandingLiftStretchedArms.main.any` | todo | |

