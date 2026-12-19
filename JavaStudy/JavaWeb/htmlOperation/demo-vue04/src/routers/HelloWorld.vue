<script setup>
import {createRouter,createWebHistory} from 'vue-router'
import Home from '../components/home.vue'
import List from '../components/list.vue'
import Add from '../components/add.vue'

const router = createRouter(
                            history:createWebHistory(),
                              {
                              {
                              path:'/home',
                              component:Home},
                              {
                                path:'/list',
                                component:List
                              },
                              {
                                path:'/add',
                                component:Add
                              }
                              })
  
</script>

<template>

</template>

<style scoped>

</style>