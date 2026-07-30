import api from "../../src/utils/axios"

const getCurrentUser = async () => {

    try {
        const response = await api.get("/api/me");
        console.log("Current user data:", response.data);
        return response.data?.user;
    } catch (error) {
        console.error("API Error:", error.response?.data?.detail || error.message);
        return null;
    }
};

export { getCurrentUser };