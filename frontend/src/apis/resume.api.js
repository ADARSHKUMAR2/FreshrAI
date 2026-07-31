import api from "../utils/axios"

export const getResume = async () => {
    try {
        const response = await api.get("/resume/api/getResume")
        console.log(response.data)
        return response.data
    } catch (error) {
        console.log(error)
        return null
    }
}