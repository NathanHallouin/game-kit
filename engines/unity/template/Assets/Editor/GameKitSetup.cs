using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Crée la scène de départ à la première ouverture, selon Assets/gamekit_mode.txt.
[InitializeOnLoad]
public static class GameKitSetup
{
    const string Scene = "Assets/Scenes/Main.unity";

    static GameKitSetup() => EditorApplication.delayCall += Create;

    static void Create()
    {
        if (File.Exists(Scene)) return;
        var scene = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
        if (File.ReadAllText("Assets/gamekit_mode.txt").Trim() == "2d")
            Camera.main.orthographic = true;
        else
        {
            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
            floor.name = "Floor";
            floor.transform.localScale = new Vector3(2, 1, 2);
        }
        Directory.CreateDirectory("Assets/Scenes");
        EditorSceneManager.SaveScene(scene, Scene);
    }
}
